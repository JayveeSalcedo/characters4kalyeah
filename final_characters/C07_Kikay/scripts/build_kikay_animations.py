"""
Hero #5: C07_Kikay (Seeker — Pogs / Eroplanong Papel / Chinese Garter) — Complete 10-Clip Game-Ready Animation Suite
Blender 5.3.0 | 30 fps | Canonical 81-Bone + 17-Bone 2-Segment Skirt Rig Engine | ZERO .scale fcurves | Rest-Roll-Agnostic Auto-IK

Clips baked onto C07_Kikay_Armature (98 bones: 81 canonical incl. `pouch_swing` + `skirt_root` + 16 2-seg skirt bones,
saved in C07_Kikay_AllSkills_Animations.blend):
  Skill 1 — Pogs (Holographic Collectible Slammer/Pog Disc):
    1. AN_C07_Kikay_Pog_Equip            (1..22)  : Sassy left hip-pop, pulls shiny pog from pouch, balances upright on right thumb & index
    2. AN_C07_Kikay_Pog_HoldLoop         (1..48)  : Seamless sassy Seeker poise — left hand perched at hip, right hand balancing pog on thumb
    3. AN_C07_Kikay_Pog_FlipCast         (1..28)  : Snappy upward-forward coin-flip thumb-flick launch, eyes tracking glossy arc, bouncy return
  Skill 2 — Eroplanong Papel (Ribbon-Trimmed Paper Airplane):
    4. AN_C07_Kikay_Plane_Equip          (1..22)  : Brings folded paper plane up with both hands, pinches nose crease neatly, raises into poise
    5. AN_C07_Kikay_Plane_HoldLoop       (1..48)  : Seamless graceful elevated paper-plane aiming poise beside right cheek, left arm balanced
    6. AN_C07_Kikay_Plane_Throw          (1..30)  : Brisk left-foot step, silky straight aerodynamic glide release, dainty back-foot toe-point lift
  Skill 3 — Chinese Garter (Stretched Rainbow Rubber-Band Tripwire):
    7. AN_C07_Kikay_Garter_Equip         (1..22)  : Pulls rainbow rubber-band garter taut between both hands at chest height + elastic test-tug
    8. AN_C07_Kikay_Garter_HoldLoop      (1..48)  : Seamless ~0.42m taut double-hand garter stretch w/ rhythmic elastic pull-and-ease bobbing
    9. AN_C07_Kikay_Garter_PlantCast     (1..32)  : Nimble half-kneel/low lunge (zero skirt clip!), SNAPS both arms wide pinning garter, spring up

  Shared Target Clip (proportion-adaptive across ALL 12 canonical Youngstars, skirt & pouch_swing safe!):
   10. AN_C07_Kikay_Target_Garter_Tripped (1..32) : Seamless loop — comical tight-ankled rubber-band-tangled hobble-stumble shaking shins free

Exporter & Reusable Engine API:
  Exposes `get_kikay_action_evaluators()`, `get_shared_target_evaluators()`, `eval_target_garter_tripped`,
  `bake_canonical_action`, `solve_limb_ik` (`solve_2bone_ik_auto`), `aim_bone_world` (`aim_bone_world_y`),
  `ground_feet_flat`, `zero_scale_fcurves` (`strip_scale_fcurves`), `apply_kid_pose`, `KIKAY_CLIPS`, and `TARGET_CLIPS`
  matching `build_paeng_animations.py` so Unity exporters can import and bake natively onto ALL 12 Youngstars.

Blender 5.3 APIs used:
  - action.layers / strip.channelbags (slotted actions in Blender 5.x)
  - scene.render.engine = 'BLENDER_EEVEE'
  - bpy.data.meshes / bmesh / mathutils / bpy.data.images (numpy pixel compositing)
"""

import math
import os
import shutil
import tempfile
import bpy
import bmesh
import numpy as np
from mathutils import Vector, Euler, Quaternion, Matrix

MM = 0.001
FPS = 30

CHARS_ROOT   = "/Users/virgiliosalcedo/Desktop/KALYEAH-PREP/final characters"
KIKAY_BLEND  = os.path.join(CHARS_ROOT, "C07_Kikay",  "C07_Kikay.blend")
PAENG_BLEND  = os.path.join(CHARS_ROOT, "C06_Paeng",  "C06_Paeng.blend")
ORIANG_BLEND = os.path.join(CHARS_ROOT, "C05_Oriang", "C05_Oriang.blend")
JOPAY_BLEND  = os.path.join(CHARS_ROOT, "C04_Jopay",  "C04_Jopay.blend")
INGGO_BLEND  = os.path.join(CHARS_ROOT, "C03_Inggo",  "C03_Inggo.blend")
OUT_BLEND    = os.path.join(CHARS_ROOT, "C07_Kikay",  "C07_Kikay_AllSkills_Animations.blend")
QA_LOCAL_PNG = os.path.join(CHARS_ROOT, "C07_Kikay",  "kikay_animations_qa.png")
QA_BRAIN_PNG = "/Users/virgiliosalcedo/.gemini/antigravity/brain/1c81d245-8a3b-4b48-b73e-57ee6e51b159/kikay_animations_qa.png"

WITNESS_STAGE_X = 2.40   # Witness target C06_Paeng X position in showcase stage

# Reference rig proportions (C03_Inggo) for proportion-adaptive shared target clip across all 12 kids
REF_PEL_Z     = 0.4666
REF_SH_Z      = 0.6735
REF_FT_Z      = 0.0566
REF_USABLE_LG = REF_PEL_Z - REF_FT_Z   # 0.4100 m
REF_ARM_LEN   = 0.2463

# Calibrated Kikay prop dimensions (1 Blender unit = 1 metre)
PALM_GRIP_OFFSET = 0.036
POG_DIAMETER     = 58.0 * MM
POG_THICKNESS    = 5.2 * MM
PLANE_LEN        = 205.0 * MM
PLANE_SPAN       = 138.0 * MM
PLANE_KEEL_H     = 36.0 * MM
GARTER_BAND_RAD  = 6.4 * MM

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
# Reused directly from build_paeng_animations.py + enhanced 2-seg pleated skirt drape safety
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
    # 7mm cushion below full extension prevents knee/elbow hyperextension cleanly!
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


def pose_fingers(arm, side, curl=0.45, spread=0.25, grip_style='default'):
    sign = -1.0 if side == 'l' else 1.0
    if grip_style == 'pog_flip':
        # Curled index cradle + poised thumb ready to coin-flip the shiny pog!
        per_finger = [0.76, 0.82, 0.78, 0.42]
        splay_mult = 0.22
    elif grip_style == 'pog_flicked':
        # Snappy post-flick flourish: thumb flicked upright, index relaxed, dainty pinky flair!
        per_finger = [0.22, 0.48, 0.56, 0.16]
        splay_mult = 0.55
    elif grip_style == 'hip_sass':
        # Confident sassy hand perched gracefully near hip/waist!
        per_finger = [0.28, 0.34, 0.40, 0.32]
        splay_mult = 0.38
    elif grip_style == 'plane_pinch':
        # Delicate aerodynamic thumb-index pinch on folded paper-plane keel, dainty fanned outer fingers!
        per_finger = [0.56, 0.32, 0.24, 0.16]
        splay_mult = 0.44
    elif grip_style == 'garter_grip':
        # Nimble taut pinch-hook stretching colorful Chinese Garter rubber-band chain!
        per_finger = [0.74, 0.82, 0.84, 0.76]
        splay_mult = 0.18
    elif grip_style == 'pinch':
        per_finger = [0.42, 0.48, 0.72, 0.78]
        splay_mult = 0.24
    elif grip_style == 'grace':
        per_finger = [0.10, 0.16, 0.24, 0.14]
        splay_mult = 0.64
    elif grip_style == 'open':
        per_finger = [0.04, 0.06, 0.08, 0.10]
        splay_mult = 0.96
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

    if grip_style == 'pog_flip':
        thumb_spec = [("01", sign * 36.0, -sign * 26.0), ("02", sign * 34.0, 0.0), ("03", sign * 18.0, 0.0)]
    elif grip_style == 'pog_flicked':
        thumb_spec = [("01", -sign * 8.0, -sign * 18.0), ("02", -sign * 10.0, 0.0), ("03", -sign * 6.0, 0.0)]
    elif grip_style == 'hip_sass':
        thumb_spec = [("01", sign * 16.0, -sign * 18.0), ("02", sign * 14.0, 0.0), ("03", sign * 10.0, 0.0)]
    elif grip_style == 'plane_pinch':
        thumb_spec = [("01", sign * 32.0, -sign * 24.0), ("02", sign * 28.0, 0.0), ("03", sign * 16.0, 0.0)]
    elif grip_style == 'garter_grip':
        thumb_spec = [("01", sign * 38.0, -sign * 26.0), ("02", sign * 34.0, 0.0), ("03", sign * 24.0, 0.0)]
    elif grip_style == 'pinch':
        thumb_spec = [("01", sign * 30.0, -sign * 22.0), ("02", sign * 24.0, 0.0), ("03", sign * 16.0, 0.0)]
    elif grip_style == 'grace':
        thumb_spec = [("01", sign * 10.0, -sign * 14.0), ("02", sign * 8.0, 0.0), ("03", sign * 6.0, 0.0)]
    else:
        c = curl if grip_style != 'open' else 0.05
        thumb_spec = [
            ("01", sign * (10.0 + 26.0 * c), -sign * 10.0),
            ("02", sign * (8.0 + 36.0 * c), 0.0),
            ("03", sign * (6.0 + 30.0 * c), 0.0),
        ]
    for seg, rx, rz in thumb_spec:
        pb = arm.pose.bones.get(f"thumb_{seg}_{side}")
        if pb:
            set_bone_rot_local(pb, rx_deg=rx, ry_deg=0.0, rz_deg=rz)


def pose_pouch_and_skirt(
    arm,
    pelvis_pitch=0.0, pelvis_roll=0.0, pelvis_yaw=0.0,
    pouch_out_deg=4.0, pouch_back_deg=0.0,
    skirt_billow=6.5, skirt_swish_yaw=0.0,
    skirt_wave_phase=0.0, skirt_wave_amp=0.0,
    skirt_wind_xy=(0.0, 0.0),
):
    """
    Secondary motion for canonical `pouch_swing` (present on ALL 12 Youngstars!)
    plus upgraded leg-clearance-safe layered skirt drape on ALL skirted girls
    (C07_Kikay 2-seg pleated mini skirt, C05_Oriang 3-seg tiered skirt, C01_Narda).
    Guarantees ZERO thigh/knee clipping even in deep low lunges & hip-pop poses!
    """
    # 1. Skirted girls (C07_Kikay 2-seg, C05_Oriang 3-seg, C01_Narda) — compute flare FIRST so pouch clears skirt!
    pb_root = arm.pose.bones.get("skirt_root")
    fr_flare_deg = 0.0
    if pb_root is not None:
        has_03 = arm.pose.bones.get("skirt_f_03") is not None
        yaw_q = Quaternion(Vector((0.0, 0.0, 1.0)), deg(pelvis_yaw))
        fwd_w = (yaw_q @ Vector((0.0, -1.0, 0.0))).normalized()
        right_w = (yaw_q @ Vector((-1.0, 0.0, 0.0))).normalized()
        up_z = Vector((0.0, 0.0, 1.0))

        # Measure how far each thigh swings forward (-Y) or backward (+Y) relative to vertical!
        # On 2-seg pleated mini skirts (C07_Kikay), inner pleat valleys sit only ~3-8mm off the thigh in rest pose,
        # so pitching skirt_root gently forward with the forward-stepping thigh lifts the entire front pleat bell
        # cleanly over the thigh WITHOUT over-rotating any single segment bone!
        thigh_fwd_ang = {'l': 0.0, 'r': 0.0}
        thigh_back_ang = {'l': 0.0, 'r': 0.0}
        for side in ('l', 'r'):
            pb_th = arm.pose.bones.get(f"thigh_{side}")
            pb_cf = arm.pose.bones.get(f"calf_{side}")
            if pb_th and pb_cf:
                tv = (arm.matrix_world @ pb_cf.head) - (arm.matrix_world @ pb_th.head)
                fwd_proj = tv.dot(fwd_w)
                down_proj = max(0.03, -tv.z)
                ang = math.degrees(math.atan2(fwd_proj, down_proj))
                thigh_fwd_ang[side] = max(0.0, ang)
                thigh_back_ang[side] = max(0.0, -ang)

        max_fwd_thigh = max(thigh_fwd_ang['l'], thigh_fwd_ang['r'])
        # Calibrated front-skirt root assist: clears recessed inner pleat valleys on forward steps & low lunges
        # while keeping the pleated hem draped naturally downward over the thighs (zero tutu flip!).
        root_lift_deg = 0.0 if has_03 else clamp((max_fwd_thigh - 10.0) * 0.48, 0.0, 21.0)
        asym_fwd = thigh_fwd_ang['l'] - thigh_fwd_ang['r']
        root_roll_help = 0.0 if has_03 else clamp(asym_fwd * 0.12, -5.5, 5.5)

        # World-space skirt_root orientation: gravity counter-pitch + calibrated front-lunge drape assist!
        root_pitch_x = clamp(pelvis_pitch * 0.85 - root_lift_deg, -34.0, 16.0)
        root_roll_y  = clamp(-pelvis_roll * (0.45 if has_03 else 0.68) + root_roll_help, -13.0, 13.0)
        q_grav = Quaternion(Vector((1.0, 0.0, 0.0)), deg(root_pitch_x)) @ \
                 Quaternion(Vector((0.0, 1.0, 0.0)), deg(root_roll_y))
        apply_bone_world_delta_rot(arm, pb_root, q_grav)
        bpy.context.view_layer.update()

        pel_w = arm.matrix_world @ arm.pose.bones["pelvis"].head
        pel_rest_z = arm.data.bones["pelvis"].head_local.z
        crouch_drop = max(0.0, pel_rest_z - pel_w.z)
        crouch_front_extra = clamp(crouch_drop * (115.0 if has_03 else 132.0), 0.0, 18.0)

        # Pleat-valley clearance spheres along both thighs!
        # For 2-seg deeply pleated skirts (Kikay), include +16mm valley recess cushion so inner pleat folds NEVER clip!
        r_pad = 0.0 if has_03 else 0.016
        thigh_spheres = []
        for side in ('l', 'r'):
            pb_th = arm.pose.bones.get(f"thigh_{side}")
            pb_cf = arm.pose.bones.get(f"calf_{side}")
            if pb_th and pb_cf:
                p_th = arm.matrix_world @ pb_th.head
                p_cf = arm.matrix_world @ pb_cf.head
                for frac, rad_p in (
                    (0.16, 0.068 + r_pad),
                    (0.32, 0.075 + r_pad),
                    (0.52, 0.080 + r_pad),
                    (0.75, 0.080 + r_pad),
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
            pb_end = arm.pose.bones.get(f"skirt_{cname}_03") or arm.pose.bones.get(f"skirt_{cname}_02") or pb1
            if pb1 is None or pb_end is None:
                chain_flares.append(clamp(skirt_billow + ripple, 2.0, 56.0))
                chain_push_dirs.append(rad_w.copy())
                continue
            p1_head = arm.matrix_world @ pb1.head
            # For 2-seg pleated skirts, check inner-pleat midpoint (_01.tail) AND hem (_02.tail)!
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

            # Natural flare angle of this chain BEFORE adding per-chain flare
            nat_ang = 90.0
            for p_chk in p_check_pts:
                nv = p_chk - p1_head
                nr = max(0.0, nv.x * fwd_bias_dir.x + nv.y * fwd_bias_dir.y)
                ndz = max(0.045, -nv.z)
                nat_ang = min(nat_ang, math.degrees(math.atan2(nr, ndz)))

            leg_extra = 0.0
            for sp_c, sp_r in thigh_spheres:
                rel = sp_c - p1_head
                dz = -rel.z
                if dz < 0.008 or dz > 0.30:
                    continue
                dz_eff = max(0.042, dz)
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

            # For 2-seg pleated skirt, ensure direct front thigh angle guarantees pleat-valley clearance without over-flipping!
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

            front_bias = crouch_front_extra if cname in ("f", "fl", "fr") else (crouch_front_extra * 0.42)
            max_tot = 56.0 if has_03 else 51.0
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

            if has_03:
                seg_specs = [
                    ("01", flare_tot * 0.72, skirt_swish_yaw * 0.25, wind_mag * 0.30),
                    ("02", flare_tot * 0.18 + hem_ripple * 0.40, skirt_swish_yaw * 0.40, wind_mag * 0.40),
                    ("03", flare_tot * 0.10 + hem_ripple * 0.60, skirt_swish_yaw * 0.35, wind_mag * 0.30),
                ]
            else:
                # 2-segment pleated skirt (C07_Kikay): put 84% on hip-pivot _01 so recessed inner pleat valleys
                # clear upper thighs, while _02 drapes gently downward over the outer thigh silhouette!
                seg_specs = [
                    ("01", flare_tot * 0.84, skirt_swish_yaw * 0.35, wind_mag * 0.40),
                    ("02", flare_tot * 0.16 + hem_ripple * 0.55, skirt_swish_yaw * 0.65, wind_mag * 0.60),
                ]
            for seg, f_deg, sw_deg, w_deg in seg_specs:
                pb = arm.pose.bones.get(f"skirt_{cname}_{seg}")
                if pb is None:
                    continue
                q_fl = Quaternion(flare_ax, deg(clamp(f_deg, -4.0, 39.0)))
                q_sw = Quaternion(up_z,     deg(clamp(sw_deg, -14.0, 14.0)))
                q_wd = Quaternion(wind_ax,  deg(clamp(w_deg, -10.0, 10.0))) if wind_mag > 1e-4 else Quaternion((1, 0, 0, 0))
                apply_bone_world_delta_rot(arm, pb, q_sw @ q_wd @ q_fl)
                bpy.context.view_layer.update()

    # 2. Canonical waist ammo pouch (`pouch_swing` on front-right hip, X < 0, Y < 0)
    pb_pouch = arm.pose.bones.get("pouch_swing")
    if pb_pouch is not None:
        # Extra outward lift automatically clears flared right-front pleated skirt!
        skirt_pouch_clear = max(0.0, (fr_flare_deg - 10.0) * 0.55)
        grav_x = clamp(pelvis_pitch * 0.55 + pouch_back_deg - skirt_pouch_clear * 0.35, -55.0, 22.0)
        out_y  = clamp(-pelvis_roll * 0.40 + pouch_out_deg + skirt_pouch_clear * 0.65, -10.0, 38.0)
        q_pouch = Quaternion(Vector((0.0, 1.0, 0.0)), deg(out_y)) @ Quaternion(Vector((1.0, 0.0, 0.0)), deg(grav_x))
        apply_bone_world_delta_rot(arm, pb_pouch, q_pouch)

    # 3. Optional hip bag (Oriang portability)
    pb_b1 = arm.pose.bones.get("bag_01")
    pb_b2 = arm.pose.bones.get("bag_02")
    if pb_b1 is not None:
        q_b1 = Quaternion(Vector((0.0, 1.0, 0.0)), deg(clamp(pouch_out_deg, -14.0, 18.0))) @ \
               Quaternion(Vector((1.0, 0.0, 0.0)), deg(clamp(pouch_back_deg, -14.0, 14.0)))
        apply_bone_world_delta_rot(arm, pb_b1, q_b1)
    if pb_b2 is not None:
        bpy.context.view_layer.update()
        q_b2 = Quaternion(Vector((0.0, 1.0, 0.0)), deg(clamp(pouch_out_deg * 0.45, -8.0, 10.0))) @ \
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
    foot_l_xy=( 0.112, -0.045), foot_r_xy=(-0.112,  0.045),
    foot_l_z=0.0, foot_r_z=0.0,
    foot_l_pitch=0.0, foot_r_pitch=0.0,
    foot_l_yaw=0.0, foot_r_yaw=0.0,
    ball_l_flat=False, ball_r_flat=False,
    knee_l_bias=Vector(( 0.14, -0.38, -0.10)),
    knee_r_bias=Vector((-0.14, -0.38, -0.10)),
    hand_l_tgt=Vector(( 0.21, -0.12, 0.56)),
    hand_r_tgt=Vector((-0.21, -0.12, 0.56)),
    elbow_l_off=Vector(( 0.22,  0.20, -0.14)),
    elbow_r_off=Vector((-0.22,  0.20, -0.14)),
    hand_aim_l=Vector(( 0.14, -0.70, -0.68)),
    hand_aim_r=Vector((-0.14, -0.70, -0.68)),
    palm_l=None, palm_r=None,
    hand_curl_l=0.35, hand_curl_r=0.35,
    hand_spread_l=0.30, hand_spread_r=0.30,
    grip_l='default', grip_r='default',
    blink_l=0.0, blink_r=0.0,
    pouch_out_deg=4.0, pouch_back_deg=0.0,
    skirt_billow=7.0, skirt_swish_yaw=0.0,
    skirt_wave_phase=0.0, skirt_wave_amp=0.0,
    skirt_wind_xy=(0.0, 0.0),
    proportional=False,
):
    """
    Rest-origin-normalized, rest-roll-agnostic pose applier for ALL 12 KALYEAH Youngstars!
    """
    clear_pose(arm)
    bones = arm.data.bones
    base_y = bones["pelvis"].head_local.y
    pel_rest_z = bones["pelvis"].head_local.z
    sh_rest_z  = bones["upperarm_l"].head_local.z
    foot_rest_z = bones["foot_l"].head_local.z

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
        stride_scale = lerp(1.0, leg_ratio, 0.72)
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

    set_bone_world_offset(arm, "pelvis", Vector((pelvis_dx, pelvis_dy, tot_pelvis_dz)))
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

    hl = Vector((hand_l_tgt.x * hand_xy_scale, hand_l_tgt.y * hand_xy_scale + base_y, hand_l_tgt.z + tot_hand_z_sh))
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

    # Secondary waist pouch + 2-seg/3-seg skirt drape (active automatically where bones exist!)
    bpy.context.view_layer.update()
    pose_pouch_and_skirt(
        arm,
        pelvis_pitch=pelvis_pitch, pelvis_roll=pelvis_roll, pelvis_yaw=pelvis_yaw,
        pouch_out_deg=pouch_out_deg, pouch_back_deg=pouch_back_deg,
        skirt_billow=skirt_billow, skirt_swish_yaw=skirt_swish_yaw,
        skirt_wave_phase=skirt_wave_phase, skirt_wave_amp=skirt_wave_amp,
        skirt_wind_xy=skirt_wind_xy,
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
# BASE READY STANCES (Kikay Sassy Stylish Seeker Ready)
# C07_Kikay measured proportions: pelZ=0.5212, footZ=0.0644, shZ=0.7438, armL=0.2696, legL=0.4443
# ---------------------------------------------------------------------------
def eval_kikay_ready(u=0.0):
    """Stylish, sassy, bows-and-ribbons Seeker ready stance w/ cute left hip-pop contrapposto."""
    w = u * 2.0 * math.pi
    b = math.sin(w)
    return dict(
        pelvis_dx=0.022, pelvis_dy=0.0, pelvis_dz=-0.026 + 0.007 * b,
        pelvis_pitch=-4.0, pelvis_roll=-5.5, pelvis_yaw=6.0,
        spine_pitch=-2.0, spine_roll=6.5, spine_yaw=-5.0,
        head_pitch=5.0, head_roll=-6.0, head_yaw=3.0,
        clav_lift_l=5.0, clav_lift_r=6.0,
        clav_fwd_l=2.0, clav_fwd_r=3.0,
        foot_l_xy=( 0.108, -0.048), foot_r_xy=(-0.118,  0.042),
        foot_l_z=0.0, foot_r_z=0.0,
        foot_l_pitch=0.0, foot_r_pitch=0.0,
        foot_l_yaw=10.0, foot_r_yaw=-16.0,
        ball_l_flat=False, ball_r_flat=False,
        knee_l_bias=Vector(( 0.14, -0.38, -0.08)),
        knee_r_bias=Vector((-0.15, -0.38, -0.08)),
        hand_l_tgt=Vector(( 0.210, -0.095, 0.565 + 0.007 * b)),
        hand_r_tgt=Vector((-0.210, -0.105, 0.565 + 0.007 * b)),
        elbow_l_off=Vector(( 0.24,  0.18, -0.10)),
        elbow_r_off=Vector((-0.24,  0.18, -0.10)),
        hand_aim_l=Vector(( 0.16, -0.62, -0.76)),
        hand_aim_r=Vector((-0.16, -0.62, -0.76)),
        palm_l=Vector((-0.88, -0.22, -0.22)),
        palm_r=Vector(( 0.88, -0.22, -0.22)),
        hand_curl_l=0.28, hand_curl_r=0.28,
        hand_spread_l=0.38, hand_spread_r=0.38,
        grip_l='grace', grip_r='grace',
        pouch_out_deg=5.0, pouch_back_deg=1.0,
        skirt_billow=8.0, skirt_swish_yaw=2.0 * b,
        skirt_wave_phase=w, skirt_wave_amp=1.8,
    )


# ===========================================================================
# SKILL 1 — POGS (Equip 22f, HoldLoop 48f, FlipCast 28f)
# Stylish sassy Seeker with holographic Pog balanced on right thumb & snappy coin-flip!
# ===========================================================================
def eval_pog_hold_loop(u):
    """
    2. AN_C07_Kikay_Pog_HoldLoop (1..48, seamless 0.000000m loop!):
    Stylish sassy Seeker poise — left hand perched playfully near left hip/waist with wide crisp elbow gap,
    right hand held out forward balancing her holographic pog upright on curled thumb & index finger,
    subtle confident bouncy hip sway & playful head tilt!
    (QA PANEL 1 at f12 -> u = 11/47 ~ 0.234!)
    """
    w  = u * 2.0 * math.pi
    s1 = math.sin(w)
    c1 = math.cos(w)
    s2 = math.sin(2.0 * w)
    c2 = math.cos(2.0 * w)
    bounce = 0.5 - 0.5 * c2

    return dict(
        pelvis_dx=0.032 + 0.011 * s1,               # sassy left hip-pop swaying playfully!
        pelvis_dy=-0.005 + 0.005 * c1,
        pelvis_dz=-0.034 + 0.011 * c2,
        pelvis_pitch=-4.0 - 1.5 * bounce,
        pelvis_roll=-7.5 - 2.5 * s1,                # classic stylish contrapposto hip tilt!
        pelvis_yaw=11.0 + 4.0 * s1,
        spine_pitch=-2.0 - 1.0 * bounce,
        spine_roll=8.5 + 2.8 * s1,                  # upper torso counters hip pop for crisp S-curve!
        spine_yaw=-9.0 - 3.5 * s1,
        head_pitch=7.0 + 1.5 * bounce,
        head_roll=-10.0 - 3.5 * s1,                 # cheeky confident chin/head tilt!
        head_yaw=6.0 + 7.5 * s1,
        clav_lift_l=8.0 + 2.5 * bounce,
        clav_lift_r=10.0 + 3.0 * bounce,
        clav_fwd_l=4.0,
        clav_fwd_r=15.0 + 2.5 * c1,
        foot_l_xy=( 0.112, -0.068),
        foot_r_xy=(-0.122,  0.048),
        foot_l_z=0.0, foot_r_z=0.0,
        foot_l_pitch=0.0, foot_r_pitch=0.0,
        foot_l_yaw=14.0, foot_r_yaw=-20.0,
        ball_l_flat=False, ball_r_flat=False,
        knee_l_bias=Vector(( 0.15, -0.40, -0.06)),
        knee_r_bias=Vector((-0.16, -0.38, -0.06)),
        # Left hand perched sassily on her left side-hip with crisp triangular elbow daylight gap!
        hand_l_tgt=Vector(( 0.160 + 0.009 * s1,  0.004, 0.570 + 0.010 * c2)),
        elbow_l_off=Vector(( 0.30,  0.16,  0.04)),
        hand_aim_l=Vector((-0.52, -0.34, -0.78)),
        palm_l=Vector((-0.90, -0.22, -0.36)),
        hand_curl_l=0.30, hand_spread_l=0.38, grip_l='hip_sass',
        # Right hand held gracefully forward balancing holographic pog on curled thumb & index!
        hand_r_tgt=Vector((-0.125 + 0.010 * s1, -0.236 - 0.010 * c1, 0.692 + 0.016 * c2 + 0.006 * s2)),
        elbow_r_off=Vector((-0.26,  0.08, -0.14)),
        hand_aim_r=Vector(( 0.10, -0.92,  0.36)),
        palm_r=Vector(( 0.72, -0.18,  0.66)),       # thumb perched neatly on top/inner rim balancing pog!
        hand_curl_r=0.72, hand_spread_r=0.22, grip_r='pog_flip',
        blink_l=0.0, blink_r=0.0,
        pouch_out_deg=8.0 + 2.0 * bounce, pouch_back_deg=2.0 * c2,
        skirt_billow=11.0 + 1.5 * bounce,
        skirt_swish_yaw=7.0 * s1,
        skirt_wave_phase=w, skirt_wave_amp=2.6,
    )


def eval_pog_equip(u):
    """
    1. AN_C07_Kikay_Pog_Equip (1..22, non-loop):
      f1..f10  : Pops hip sassily to the left, pulls her prized shiny pog disc from right-hip pouch
      f12..f22 : Sweeps right hand up & balances pog upright atop curled right thumb & index ready to flip!
    """
    ready = eval_kikay_ready(0.0)
    hold0 = eval_pog_hold_loop(0.0)

    pouch_grab = dict(
        pelvis_dx=0.044, pelvis_dy=0.004, pelvis_dz=-0.046,
        pelvis_pitch=-7.0, pelvis_roll=-9.5, pelvis_yaw=14.0,
        spine_pitch=-6.0, spine_roll=9.5, spine_yaw=-14.0,
        head_pitch=-8.0, head_roll=-11.0, head_yaw=-16.0,  # glancing cheekily down-right at her pouch!
        clav_lift_l=9.0, clav_lift_r=2.0, clav_fwd_l=4.0, clav_fwd_r=10.0,
        foot_l_xy=( 0.112, -0.062), foot_r_xy=(-0.122,  0.045),
        foot_l_z=0.0, foot_r_z=0.0,
        foot_l_pitch=0.0, foot_r_pitch=0.0,
        foot_l_yaw=14.0, foot_r_yaw=-18.0,
        ball_l_flat=False, ball_r_flat=False,
        knee_l_bias=Vector(( 0.15, -0.39, -0.06)),
        knee_r_bias=Vector((-0.16, -0.38, -0.06)),
        # Left hand already popping onto left hip sassily!
        hand_l_tgt=Vector(( 0.168, -0.028, 0.552)),
        elbow_l_off=Vector(( 0.30,  0.14,  0.02)),
        hand_aim_l=Vector((-0.44, -0.36, -0.82)),
        palm_l=Vector((-0.90, -0.20, -0.38)),
        hand_curl_l=0.32, hand_spread_l=0.38, grip_l='hip_sass',
        # Right hand dipping cleanly to her right-hip ammo pouch (zero skirt/pouch collision!)
        hand_r_tgt=Vector((-0.148, -0.105, 0.525)),
        elbow_r_off=Vector((-0.27,  0.16, -0.04)),
        hand_aim_r=Vector(( 0.24, -0.58, -0.78)),
        palm_r=Vector(( 0.88, -0.20, -0.42)),
        hand_curl_r=0.64, hand_spread_r=0.22, grip_r='pinch',
        pouch_out_deg=11.0, pouch_back_deg=-4.0,
        skirt_billow=9.5, skirt_swish_yaw=6.0,
        skirt_wave_phase=0.6, skirt_wave_amp=2.4,
    )

    flourish_hi = dict(hold0)
    flourish_hi["pelvis_dz"] = -0.024
    flourish_hi["head_pitch"] = 11.0
    flourish_hi["head_roll"] = -13.0
    flourish_hi["hand_r_tgt"] = Vector((-0.138, -0.232, 0.728))
    flourish_hi["hand_aim_r"] = Vector(( 0.10, -0.86,  0.48))
    flourish_hi["skirt_billow"] = 11.0
    flourish_hi["skirt_swish_yaw"] = -5.0

    if u < 0.42:
        return blend_pose_dicts(ready, pouch_grab, smoothstep(u / 0.42))
    elif u < 0.74:
        s = (u - 0.42) / 0.32
        res = blend_pose_dicts(pouch_grab, flourish_hi, ease_out_cubic(s))
        arc = math.sin(s * math.pi)
        res["hand_r_tgt"] = res["hand_r_tgt"] + Vector((-0.055 * arc, -0.030 * arc, 0.025 * arc))
        return res
    else:
        return blend_pose_dicts(flourish_hi, hold0, smoothstep((u - 0.74) / 0.26))


def eval_pog_flip_cast(u):
    """
    3. AN_C07_Kikay_Pog_FlipCast (1..28, non-loop):
      f1..f7   : Snappy dip anticipation loading the thumb-flick spring
      f10..f14 : Crisp upward-forward COIN-FLIP THUMB-FLICK launching spinning pog high into the air!
      f15..f22 : Eyes track its glossy arc upward with a playful hair/chin tilt!
      f23..f28 : Smooth buoyant return to ready stance!
    (QA PANEL 2 at f12 -> u = 11/27 ~ 0.407!)
    """
    hold0 = eval_pog_hold_loop(0.0)
    ready = eval_kikay_ready(0.0)

    dip_load = dict(
        pelvis_dx=0.028, pelvis_dy=0.012, pelvis_dz=-0.072,
        pelvis_pitch=-9.0, pelvis_roll=-6.5, pelvis_yaw=-8.0,
        spine_pitch=-8.0, spine_roll=7.5, spine_yaw=-10.0,
        head_pitch=-4.0, head_roll=-7.0, head_yaw=14.0,
        clav_lift_l=7.0, clav_lift_r=4.0, clav_fwd_l=4.0, clav_fwd_r=14.0,
        foot_l_xy=( 0.115, -0.078), foot_r_xy=(-0.125,  0.055),
        foot_l_z=0.0, foot_r_z=0.0,
        foot_l_pitch=0.0, foot_r_pitch=0.0,
        foot_l_yaw=14.0, foot_r_yaw=-20.0,
        ball_l_flat=False, ball_r_flat=False,
        knee_l_bias=Vector(( 0.16, -0.40, -0.05)),
        knee_r_bias=Vector((-0.17, -0.39, -0.05)),
        hand_l_tgt=Vector(( 0.166, -0.032, 0.530)),
        elbow_l_off=Vector(( 0.30,  0.14,  0.02)),
        hand_aim_l=Vector((-0.42, -0.38, -0.82)),
        palm_l=Vector((-0.90, -0.20, -0.38)),
        hand_curl_l=0.34, hand_spread_l=0.38, grip_l='hip_sass',
        # Right hand dipped slightly loading crisp Filipino thumb-flick coil!
        hand_r_tgt=Vector((-0.130, -0.232, 0.578)),
        elbow_r_off=Vector((-0.26,  0.10, -0.14)),
        hand_aim_r=Vector(( 0.16, -0.96,  0.22)),
        palm_r=Vector(( 0.70, -0.18,  0.69)),
        hand_curl_r=0.80, hand_spread_r=0.18, grip_r='pog_flip',
        pouch_out_deg=10.0, pouch_back_deg=4.0,
        skirt_billow=11.0, skirt_swish_yaw=-6.0,
        skirt_wave_phase=0.5, skirt_wave_amp=3.2,
    )

    # CRISP UPWARD-FORWARD COIN-FLIP THUMB-FLICK! (Peak f12 -> u=0.407, QA Panel 2!)
    flick_peak = dict(
        pelvis_dx=0.044, pelvis_dy=-0.024, pelvis_dz=-0.018,
        pelvis_pitch=-2.0, pelvis_roll=-9.5, pelvis_yaw=15.0,
        spine_pitch=7.0, spine_roll=11.0, spine_yaw=13.0,     # buoyant upward chest pop & Filipino pog-flick sass!
        head_pitch=19.0, head_roll=-13.5, head_yaw=-12.0,     # bright eyes snapping up tracking the flipped pog!
        clav_lift_l=10.0, clav_lift_r=24.0, clav_fwd_l=2.0, clav_fwd_r=22.0,
        foot_l_xy=( 0.118, -0.095), foot_r_xy=(-0.125,  0.062),
        foot_l_z=0.0, foot_r_z=0.014,                         # peppy back-heel pop on grounded toe-ball!
        foot_l_pitch=0.0, foot_r_pitch=-15.0,
        foot_l_yaw=14.0, foot_r_yaw=-16.0,
        ball_l_flat=False, ball_r_flat=True,
        knee_l_bias=Vector(( 0.15, -0.40, -0.07)),
        knee_r_bias=Vector((-0.16, -0.38, -0.07)),
        # Left hand perched sassily on hip accentuating the one-handed coin-flip swagger!
        hand_l_tgt=Vector(( 0.164,  0.002, 0.584)),
        elbow_l_off=Vector(( 0.30,  0.16,  0.04)),
        hand_aim_l=Vector((-0.52, -0.34, -0.78)),
        palm_l=Vector((-0.90, -0.22, -0.36)),
        hand_curl_l=0.30, hand_spread_l=0.40, grip_l='hip_sass',
        # Right hand snapped cleanly UP & FORWARD releasing the spinning holographic pog!
        hand_r_tgt=Vector((-0.126, -0.244, 0.810)),
        elbow_r_off=Vector((-0.26,  0.05, -0.14)),
        hand_aim_r=Vector((-0.06, -0.62,  0.78)),
        palm_r=Vector(( 0.74, -0.16,  0.65)),
        hand_curl_r=0.22, hand_spread_r=0.58, grip_r='pog_flicked',
        pouch_out_deg=11.0, pouch_back_deg=-6.0,
        skirt_billow=13.5, skirt_swish_yaw=10.5,
        skirt_wave_phase=2.4, skirt_wave_amp=4.2,
        skirt_wind_xy=(2.0, -3.5),
    )

    track_arc = dict(flick_peak)
    track_arc["pelvis_dz"] = -0.026
    track_arc["spine_pitch"] = 8.0
    track_arc["head_pitch"] = 22.0          # playful chin-up gaze admiring the soaring glossy pog!
    track_arc["head_roll"] = -14.0
    track_arc["head_yaw"] = -6.0
    track_arc["foot_r_z"] = 0.0
    track_arc["foot_r_pitch"] = 0.0
    track_arc["ball_r_flat"] = False
    track_arc["hand_r_tgt"] = Vector((-0.142, -0.228, 0.802))
    track_arc["hand_aim_r"] = Vector((-0.14, -0.60,  0.78))
    track_arc["skirt_billow"] = 10.5
    track_arc["skirt_swish_yaw"] = 4.0

    if u < 0.22:
        # Snappy dip load (f1..f7)
        return blend_pose_dicts(hold0, dip_load, smoothstep(u / 0.22))
    elif u < 0.44:
        # CRISP UPWARD-FORWARD THUMB-FLICK! (f7..f13; Panel 2 at f12 => u=0.407!)
        s = (u - 0.22) / 0.22
        se = ease_out_cubic(s)
        res = blend_pose_dicts(dip_load, flick_peak, se)
        # Switch finger grip crisply to 'pog_flicked' right at snap (f10 -> u>=0.34)
        if u < 0.34:
            res["grip_r"] = 'pog_flip'
        else:
            res["grip_r"] = 'pog_flicked'
        return res
    elif u < 0.76:
        # Eyes tracking the spinning pog's glossy high arc (f14..f22)
        return blend_pose_dicts(flick_peak, track_arc, smoothstep((u - 0.44) / 0.32))
    else:
        # Smooth buoyant recovery to ready stance (f23..f28)
        return blend_pose_dicts(track_arc, ready, smoothstep((u - 0.76) / 0.24))


# ===========================================================================
# SKILL 2 — EROPLANONG PAPEL (Equip 22f, HoldLoop 48f, Throw 30f)
# Graceful poised paper-plane fold crease, elevated aim, & silky aerodynamic glide throw!
# ===========================================================================
def eval_plane_hold_loop(u):
    """
    5. AN_C07_Kikay_Plane_HoldLoop (1..48, seamless 0.000000m loop!):
    Graceful elevated paper-plane aiming poise — right hand poised beside right ear/cheek holding the
    ribbon-trimmed paper plane level & sighted dead-straight downrange, left hand delicately angled out
    for dart-throw balance, gentle breezy shoulder sway!
    (QA PANEL 3 at f12 -> u = 11/47 ~ 0.234!)
    """
    w  = u * 2.0 * math.pi
    s1 = math.sin(w)
    c1 = math.cos(w)
    s2 = math.sin(2.0 * w)
    c2 = math.cos(2.0 * w)
    breeze = 0.5 - 0.5 * c2

    return dict(
        pelvis_dx=-0.010 + 0.010 * s1,
        pelvis_dy=0.008 + 0.006 * c1,
        pelvis_dz=-0.036 + 0.011 * c2,
        pelvis_pitch=-5.0 - 1.2 * breeze,
        pelvis_roll=4.0 + 2.0 * s1,
        pelvis_yaw=-16.0 + 3.0 * s1,                # graceful angled dart-aiming profile!
        spine_pitch=-3.0 - 1.0 * breeze,
        spine_roll=3.5 + 1.8 * s1,
        spine_yaw=-12.0 + 2.5 * s1,
        head_pitch=6.0 + 1.2 * breeze,
        head_roll=-5.0 + 2.0 * s1,
        head_yaw=28.0 - 5.0 * s1,                   # eyes sighted dead-straight downrange (-Y)!
        clav_lift_l=10.0 + 2.5 * breeze,
        clav_lift_r=18.0 + 3.0 * breeze,
        clav_fwd_l=14.0,
        clav_fwd_r=-4.0 - 2.0 * c1,
        foot_l_xy=( 0.114, -0.098),
        foot_r_xy=(-0.128,  0.088),
        foot_l_z=0.0, foot_r_z=0.0,
        foot_l_pitch=0.0, foot_r_pitch=0.0,
        foot_l_yaw=10.0, foot_r_yaw=-28.0,
        ball_l_flat=False, ball_r_flat=False,
        knee_l_bias=Vector(( 0.14, -0.40, -0.06)),
        knee_r_bias=Vector((-0.18, -0.36, -0.06)),
        # Left arm delicately angled out-forward for graceful dart-glide balance!
        hand_l_tgt=Vector(( 0.212 + 0.012 * s1, -0.210 - 0.008 * c1, 0.705 + 0.014 * c2)),
        elbow_l_off=Vector(( 0.26,  0.08, -0.14)),
        hand_aim_l=Vector(( 0.34, -0.90,  0.26)),
        palm_l=Vector((-0.55, -0.25, -0.80)),
        hand_curl_l=0.14, hand_spread_l=0.62, grip_l='grace',
        # Right hand poised beside right ear/cheek holding the paper plane level & sighted downrange (-Y)!
        hand_r_tgt=Vector((-0.206 - 0.008 * s1, -0.078 - 0.014 * c1, 0.808 + 0.013 * c2 + 0.005 * s2)),
        elbow_r_off=Vector((-0.29,  0.08, -0.16)),
        hand_aim_r=Vector(( 0.04, -0.99,  0.10 + 0.04 * s2)),
        palm_r=Vector(( 0.96, -0.06,  0.26)),       # pinch keel upright cleanly!
        hand_curl_r=0.52, hand_spread_r=0.38, grip_r='plane_pinch',
        blink_l=0.0, blink_r=0.0,
        pouch_out_deg=7.0 + 2.0 * breeze, pouch_back_deg=-2.0 * s1,
        skirt_billow=11.0 + 1.5 * breeze,
        skirt_swish_yaw=5.5 * s1,
        skirt_wave_phase=w, skirt_wave_amp=2.6,
    )


def eval_plane_equip(u):
    """
    4. AN_C07_Kikay_Plane_Equip (1..22, non-loop):
      f1..f14  : Brings ribbon-trimmed folded paper plane up smoothly with both hands, pinching nose crease neatly
                 with left fingers to crisp the fold!
      f15..f22 : Raises right arm cleanly into elevated glide-throw poise (matching Plane_HoldLoop f1)!
    """
    ready = eval_kikay_ready(0.0)
    hold0 = eval_plane_hold_loop(0.0)

    crease_start = dict(
        pelvis_dx=0.010, pelvis_dy=-0.006, pelvis_dz=-0.036,
        pelvis_pitch=-6.0, pelvis_roll=-3.0, pelvis_yaw=2.0,
        spine_pitch=-8.0, spine_roll=3.0, spine_yaw=-2.0,
        head_pitch=-10.0, head_roll=-7.0, head_yaw=2.0,     # admiring & crisping the paper fold!
        clav_lift_l=10.0, clav_lift_r=10.0, clav_fwd_l=16.0, clav_fwd_r=16.0,
        foot_l_xy=( 0.112, -0.072), foot_r_xy=(-0.124,  0.065),
        foot_l_z=0.0, foot_r_z=0.0,
        foot_l_pitch=0.0, foot_r_pitch=0.0,
        foot_l_yaw=10.0, foot_r_yaw=-22.0,
        ball_l_flat=False, ball_r_flat=False,
        knee_l_bias=Vector(( 0.14, -0.39, -0.06)),
        knee_r_bias=Vector((-0.16, -0.38, -0.06)),
        hand_l_tgt=Vector(( 0.056, -0.228, 0.678)),
        elbow_l_off=Vector(( 0.26,  0.08, -0.14)),
        hand_aim_l=Vector((-0.34, -0.90,  0.26)),
        palm_l=Vector((-0.86, -0.22, -0.44)),
        hand_curl_l=0.48, hand_spread_l=0.22, grip_l='pinch',
        hand_r_tgt=Vector((-0.078, -0.220, 0.664)),
        elbow_r_off=Vector((-0.26,  0.08, -0.14)),
        hand_aim_r=Vector(( 0.24, -0.94,  0.22)),
        palm_r=Vector(( 0.88, -0.16,  0.44)),
        hand_curl_r=0.52, hand_spread_r=0.35, grip_r='plane_pinch',
        pouch_out_deg=6.0, pouch_back_deg=2.0,
        skirt_billow=8.5, skirt_swish_yaw=2.0,
        skirt_wave_phase=0.5, skirt_wave_amp=2.0,
    )

    crease_pinch = dict(crease_start)
    crease_pinch["head_roll"] = -11.0
    crease_pinch["head_pitch"] = -12.0
    # Left fingers glide neatly forward pinching the pointed paper nose crease crisp!
    crease_pinch["hand_l_tgt"] = Vector(( 0.022, -0.268, 0.688))
    crease_pinch["hand_r_tgt"] = Vector((-0.076, -0.214, 0.668))

    if u < 0.34:
        return blend_pose_dicts(ready, crease_start, smoothstep(u / 0.34))
    elif u < 0.64:
        return blend_pose_dicts(crease_start, crease_pinch, smoothstep((u - 0.34) / 0.30))
    else:
        s = (u - 0.64) / 0.36
        res = blend_pose_dicts(crease_pinch, hold0, ease_out_cubic(s))
        arc = math.sin(s * math.pi)
        res["hand_r_tgt"] = res["hand_r_tgt"] + Vector((-0.045 * arc, 0.0, 0.032 * arc))
        return res


def eval_plane_throw(u):
    """
    6. AN_C07_Kikay_Plane_Throw (1..30, non-loop):
      f1..f10  : Steps forward briskly on left foot while drawing paper plane smoothly back beside ear
      f11..f15 : Sweeps right arm forward in a silky straight aerodynamic release (Panel 4 at f13!)
      f14..f21 : Graceful trailing ribbon flourish & dainty back-foot toe-point lift behind her!
      f22..f30 : Recovers lightly back to sassy ready stance!
    (QA PANEL 4 at f13 -> u = 12/29 ~ 0.414!)
    """
    hold0 = eval_plane_hold_loop(0.0)
    ready = eval_kikay_ready(0.0)

    # Brisk left-foot step + sleek aerodynamic draw-back (f1..f10)
    step_load = dict(
        pelvis_dx=-0.012, pelvis_dy=-0.026, pelvis_dz=-0.068,
        pelvis_pitch=-10.0, pelvis_roll=5.0, pelvis_yaw=-24.0,
        spine_pitch=-7.0, spine_roll=5.0, spine_yaw=-18.0,
        head_pitch=10.0, head_roll=-5.0, head_yaw=38.0,
        clav_lift_l=12.0, clav_lift_r=19.0, clav_fwd_l=18.0, clav_fwd_r=-14.0,
        foot_l_xy=( 0.116, -0.158),                         # brisk left step forward planted flat!
        foot_r_xy=(-0.132,  0.118),
        foot_l_z=0.0, foot_r_z=0.0,
        foot_l_pitch=0.0, foot_r_pitch=0.0,
        foot_l_yaw=8.0, foot_r_yaw=-34.0,
        ball_l_flat=False, ball_r_flat=False,
        knee_l_bias=Vector(( 0.14, -0.44, -0.05)),
        knee_r_bias=Vector((-0.18, -0.34, -0.06)),
        hand_l_tgt=Vector(( 0.205, -0.245, 0.690)),
        elbow_l_off=Vector(( 0.26,  0.06, -0.14)),
        hand_aim_l=Vector(( 0.28, -0.92,  0.24)),
        palm_l=Vector((-0.55, -0.25, -0.80)),
        hand_curl_l=0.14, hand_spread_l=0.64, grip_l='grace',
        # Right hand drawn smoothly back behind right ear sighting downrange!
        hand_r_tgt=Vector((-0.192,  0.022, 0.805)),
        elbow_r_off=Vector((-0.28,  0.14, -0.14)),
        hand_aim_r=Vector(( 0.04, -0.99,  0.10)),
        palm_r=Vector(( 0.96, -0.06,  0.26)),
        hand_curl_r=0.52, hand_spread_r=0.38, grip_r='plane_pinch',
        pouch_out_deg=10.0, pouch_back_deg=-5.0,
        skirt_billow=12.5, skirt_swish_yaw=-8.5,
        skirt_wave_phase=0.8, skirt_wave_amp=3.5,
        skirt_wind_xy=(0.0, 4.5),
    )

    # SILKY STRAIGHT AERODYNAMIC RELEASE! (Peak release f12..f13, QA Panel 4 at f13 -> u=0.414!)
    glide_release = dict(
        pelvis_dx=0.022, pelvis_dy=-0.072, pelvis_dz=-0.056,
        pelvis_pitch=-13.0, pelvis_roll=-4.0, pelvis_yaw=14.0,
        spine_pitch=-8.0, spine_roll=-4.0, spine_yaw=16.0,
        head_pitch=14.0, head_roll=-6.0, head_yaw=-24.0,    # bright eyes watching the paper plane soar!
        clav_lift_l=14.0, clav_lift_r=17.0, clav_fwd_l=-8.0, clav_fwd_r=22.0,
        foot_l_xy=( 0.118, -0.165),                         # rock-solid planted flat left foot!
        foot_r_xy=(-0.132,  0.145),
        foot_l_z=0.0, foot_r_z=0.026,                       # back heel popped pushing off cleanly on flat toe-ball!
        foot_l_pitch=0.0, foot_r_pitch=-20.0,
        foot_l_yaw=8.0, foot_r_yaw=-14.0,
        ball_l_flat=False, ball_r_flat=True,
        knee_l_bias=Vector(( 0.14, -0.45, -0.05)),
        knee_r_bias=Vector((-0.15, -0.34, -0.10)),
        # Left arm sweeps gracefully wide-out-and-back in a clean elongated balance line (ZERO chicken-wing zig-zag!)
        hand_l_tgt=Vector(( 0.342,  0.082, 0.678)),
        elbow_l_off=Vector(( 0.28,  0.14, -0.04)),
        hand_aim_l=Vector(( 0.88,  0.42,  0.18)),
        palm_l=Vector((-0.24, -0.80, -0.55)),
        hand_curl_l=0.08, hand_spread_l=0.74, grip_l='grace',
        # Right arm extended smoothly STRAIGHT forward releasing the paper plane cleanly downrange!
        hand_r_tgt=Vector((-0.072, -0.338, 0.775)),
        elbow_r_off=Vector((-0.24, -0.02, -0.14)),
        hand_aim_r=Vector(( 0.04, -0.98,  0.18)),
        palm_r=Vector(( 0.90, -0.12,  0.42)),
        hand_curl_r=0.12, hand_spread_r=0.72, grip_r='grace',
        pouch_out_deg=13.0, pouch_back_deg=-9.0,
        skirt_billow=15.0, skirt_swish_yaw=9.0,
        skirt_wave_phase=2.8, skirt_wave_amp=4.6,
        skirt_wind_xy=(-2.0, 6.5),
    )

    # Dainty back-foot toe-point flourish hold (f16..f21)!
    toe_flourish = dict(glide_release)
    toe_flourish["pelvis_dx"] = 0.032
    toe_flourish["pelvis_dy"] = -0.082
    toe_flourish["pelvis_dz"] = -0.044
    toe_flourish["pelvis_pitch"] = -11.0
    toe_flourish["spine_pitch"] = -4.0
    toe_flourish["head_pitch"] = 18.0
    toe_flourish["head_roll"] = -10.0
    toe_flourish["foot_r_xy"] = (-0.130, 0.172)
    toe_flourish["foot_r_z"]  = 0.095                        # cute dainty balletic toe-point lifted cleanly off street!
    toe_flourish["foot_r_pitch"] = -28.0
    toe_flourish["ball_r_flat"] = False
    toe_flourish["hand_l_tgt"] = Vector(( 0.346,  0.088, 0.712))
    toe_flourish["hand_r_tgt"] = Vector((-0.058, -0.332, 0.798))
    toe_flourish["hand_aim_r"] = Vector(( 0.06, -0.94,  0.34))
    toe_flourish["skirt_billow"] = 16.0
    toe_flourish["skirt_wind_xy"] = (-1.5, 5.5)

    if u < 0.31:
        # Brisk forward left-foot step + sleek ear draw-back (f1..f10)
        s = smoothstep(u / 0.31)
        res = blend_pose_dicts(hold0, step_load, s)
        # Clean light step arc on left foot landing flat at u=0.31!
        res["foot_l_z"] = 0.036 * math.sin(s * math.pi)
        return res
    elif u < 0.48:
        # SILKY STRAIGHT AERODYNAMIC GLIDE RELEASE (f11..f15; Panel 4 at f13 => u=0.414!)
        s = (u - 0.31) / 0.17
        se = ease_out_cubic(s)
        res = blend_pose_dicts(step_load, glide_release, se)
        # Straight aerodynamic line for right hand (zero ugly sideways wobble!)
        res["hand_r_tgt"] = lerp_vec(step_load["hand_r_tgt"], glide_release["hand_r_tgt"], se)
        res["ball_r_flat"] = se > 0.20
        # Release fingers gracefully right at f12.5 (u >= 0.39)
        res["grip_r"] = 'grace' if u >= 0.39 else 'plane_pinch'
        return res
    elif u < 0.72:
        # Trailing ribbon flourish + dainty back-foot toe-point lift (f15..f21)
        s = smoothstep((u - 0.48) / 0.24)
        res = blend_pose_dicts(glide_release, toe_flourish, s)
        # Lift heel cleanly ahead of pointing toe so sandal tip stays strictly above Z=0.000m!
        res["foot_r_z"] = lerp(0.026, 0.095, ease_out_cubic(s))
        res["ball_r_flat"] = s < 0.25
        return res
    else:
        # Light graceful recovery back to sassy ready stance (f22..f30)
        s = (u - 0.72) / 0.28
        res = blend_pose_dicts(toe_flourish, ready, smoothstep(s))
        # Level the sandal flat BEFORE setting down so toe tip never dips below Z=0.000m!
        res["foot_r_pitch"] = lerp(-28.0, 0.0, smoothstep(min(1.0, s * 1.8)))
        res["foot_r_z"] = lerp(0.095, 0.0, smoothstep(s))
        res["ball_r_flat"] = False
        return res


# ===========================================================================
# SKILL 3 — CHINESE GARTER (Equip 22f, HoldLoop 48f, PlantCast 32f)
# Stretched rainbow rubber-band tripwire! Nimble half-kneel lunge + WIDE ARM SNAP!
# ===========================================================================
def eval_garter_hold_loop(u):
    """
    8. AN_C07_Kikay_Garter_HoldLoop (1..48, seamless 0.000000m loop!):
    Both hands stretched ~0.42 m apart at mid-chest holding the taut colorful Chinese Garter chain
    with subtle rhythmic elastic pull-and-ease bobbing while lining up the tripwire across the alley!
    """
    w  = u * 2.0 * math.pi
    s1 = math.sin(w)
    c1 = math.cos(w)
    c2 = math.cos(2.0 * w)
    tug = 0.5 - 0.5 * c2   # rhythmic elastic pull-and-ease twice per cycle!

    span_half = 0.204 + 0.026 * tug   # ~0.408 m to ~0.460 m lively elastic test-tug across chest!

    return dict(
        pelvis_dx=0.018 * s1,
        pelvis_dy=0.005 * c2,
        pelvis_dz=-0.056 + 0.014 * c2,
        pelvis_pitch=-8.0 - 2.0 * tug,
        pelvis_roll=-4.0 * s1,
        pelvis_yaw=7.5 * s1,
        spine_pitch=-6.0 - 1.5 * tug,
        spine_roll=4.5 * s1,
        spine_yaw=8.0 * s1,
        head_pitch=10.0 + 1.5 * tug,
        head_roll=-7.5 * s1,
        head_yaw=-14.0 * s1,                         # scanning left & right across the alley!
        clav_lift_l=11.0 + 3.5 * tug,
        clav_lift_r=11.0 + 3.5 * tug,
        clav_fwd_l=14.0 - 3.0 * tug,
        clav_fwd_r=14.0 - 3.0 * tug,
        foot_l_xy=( 0.132, -0.062),
        foot_r_xy=(-0.132,  0.056),
        foot_l_z=0.0, foot_r_z=0.0,
        foot_l_pitch=0.0, foot_r_pitch=0.0,
        foot_l_yaw=14.0, foot_r_yaw=-16.0,
        ball_l_flat=False, ball_r_flat=False,
        knee_l_bias=Vector(( 0.18, -0.40, -0.05)),
        knee_r_bias=Vector((-0.18, -0.40, -0.05)),
        # BOTH hands stretched ~0.42m apart at mid-chest pulling rainbow garter taut!
        hand_l_tgt=Vector(( span_half + 0.014 * s1, -0.212 + 0.008 * c2, 0.648 + 0.015 * c2)),
        elbow_l_off=Vector(( 0.28,  0.10, -0.14)),
        hand_aim_l=Vector(( 0.24, -0.92,  0.30)),
        palm_l=Vector((-0.90, -0.26,  0.34)),
        hand_curl_l=0.76, hand_spread_l=0.18, grip_l='garter_grip',
        hand_r_tgt=Vector((-span_half + 0.014 * s1, -0.212 + 0.008 * c2, 0.648 + 0.015 * c2)),
        elbow_r_off=Vector((-0.28,  0.10, -0.14)),
        hand_aim_r=Vector((-0.24, -0.92,  0.30)),
        palm_r=Vector(( 0.90, -0.26,  0.34)),
        hand_curl_r=0.76, hand_spread_r=0.18, grip_r='garter_grip',
        blink_l=0.0, blink_r=0.0,
        pouch_out_deg=8.0 + 2.5 * tug, pouch_back_deg=2.0 * c2,
        skirt_billow=10.5 + 2.0 * tug,
        skirt_swish_yaw=7.5 * s1,
        skirt_wave_phase=w, skirt_wave_amp=3.0,
    )


def eval_garter_equip(u):
    """
    7. AN_C07_Kikay_Garter_Equip (1..22, non-loop):
      f1..f15  : Pulls her stretched rainbow rubber-band Chinese Garter taut between both hands at chest height
      f16..f22 : Gives one snappy elastic test-tug & settles cleanly into Garter_HoldLoop!
    """
    ready = eval_kikay_ready(0.0)
    hold0 = eval_garter_hold_loop(0.0)

    gather_in = dict(
        pelvis_dx=0.0, pelvis_dy=0.006, pelvis_dz=-0.044,
        pelvis_pitch=-6.0, pelvis_roll=0.0, pelvis_yaw=0.0,
        spine_pitch=-6.0, spine_roll=0.0, spine_yaw=0.0,
        head_pitch=-4.0, head_roll=-6.0, head_yaw=0.0,
        clav_lift_l=8.0, clav_lift_r=8.0, clav_fwd_l=18.0, clav_fwd_r=18.0,
        foot_l_xy=( 0.122, -0.056), foot_r_xy=(-0.122,  0.050),
        foot_l_z=0.0, foot_r_z=0.0,
        foot_l_pitch=0.0, foot_r_pitch=0.0,
        foot_l_yaw=12.0, foot_r_yaw=-14.0,
        ball_l_flat=False, ball_r_flat=False,
        knee_l_bias=Vector(( 0.16, -0.39, -0.06)),
        knee_r_bias=Vector((-0.16, -0.39, -0.06)),
        hand_l_tgt=Vector(( 0.082, -0.215, 0.620)),
        elbow_l_off=Vector(( 0.26,  0.10, -0.14)),
        hand_aim_l=Vector((-0.16, -0.94,  0.28)),
        palm_l=Vector((-0.90, -0.24,  0.34)),
        hand_curl_l=0.76, hand_spread_l=0.18, grip_l='garter_grip',
        hand_r_tgt=Vector((-0.082, -0.215, 0.620)),
        elbow_r_off=Vector((-0.26,  0.10, -0.14)),
        hand_aim_r=Vector(( 0.16, -0.94,  0.28)),
        palm_r=Vector(( 0.90, -0.24,  0.34)),
        hand_curl_r=0.76, hand_spread_r=0.18, grip_r='garter_grip',
        pouch_out_deg=7.0, pouch_back_deg=2.0,
        skirt_billow=9.0, skirt_swish_yaw=0.0,
        skirt_wave_phase=0.4, skirt_wave_amp=2.0,
    )

    test_tug = dict(hold0)
    test_tug["pelvis_dz"] = -0.072
    test_tug["head_pitch"] = 12.0
    test_tug["head_roll"] = -9.0
    test_tug["clav_lift_l"] = 16.0
    test_tug["clav_lift_r"] = 16.0
    # Crisp wider elastic test-tug (~0.49m wide!)
    test_tug["hand_l_tgt"] = Vector(( 0.246, -0.200, 0.658))
    test_tug["hand_r_tgt"] = Vector((-0.246, -0.200, 0.658))
    test_tug["skirt_billow"] = 12.5

    if u < 0.34:
        return blend_pose_dicts(ready, gather_in, smoothstep(u / 0.34))
    elif u < 0.68:
        return blend_pose_dicts(gather_in, hold0, ease_out_cubic((u - 0.34) / 0.34))
    elif u < 0.84:
        # Snappy elastic test-tug! (f16..f19)
        return blend_pose_dicts(hold0, test_tug, ease_out_cubic((u - 0.68) / 0.16))
    else:
        return blend_pose_dicts(test_tug, hold0, smoothstep((u - 0.84) / 0.16))


def eval_garter_plant_cast(u):
    """
    9. AN_C07_Kikay_Garter_PlantCast (1..32, non-loop):
      f1..f12  : Dips gracefully into a nimble half-kneel / athletic low lunge (skirt flaring smoothly outward
                 with ZERO leg/thigh clipping!), gathering the rainbow garter taut in front of her knees!
      f13..f19 : SNAPS BOTH ARMS WIDE APART pinning both ends of the Chinese Garter tightly across the alley!
      f20..f32 : Springs lightly & athletically back upright into sassy ready stance!
    (QA PANEL 5 at f16 -> u = 15/31 ~ 0.484!)
    """
    hold0 = eval_garter_hold_loop(0.0)
    ready = eval_kikay_ready(0.0)

    # Nimble low athletic lunge / half-kneel gather (f10..f12)
    lunge_coil = dict(
        pelvis_dx=0.008, pelvis_dy=-0.008, pelvis_dz=-0.104,
        pelvis_pitch=-16.0, pelvis_roll=-2.5, pelvis_yaw=4.0,
        spine_pitch=-18.0, spine_roll=2.5, spine_yaw=-4.0,
        head_pitch=18.0, head_roll=-6.0, head_yaw=2.0,
        clav_lift_l=4.0, clav_lift_r=4.0, clav_fwd_l=18.0, clav_fwd_r=18.0,
        # Graceful low runner's lunge: left foot forward flat, right foot braced behind on flat toe-ball!
        foot_l_xy=( 0.148, -0.102),
        foot_r_xy=(-0.152,  0.142),
        foot_l_z=0.0, foot_r_z=0.026,
        foot_l_pitch=0.0, foot_r_pitch=-20.0,
        foot_l_yaw=14.0, foot_r_yaw=-16.0,
        ball_l_flat=False, ball_r_flat=True,
        knee_l_bias=Vector(( 0.22, -0.44, -0.02)),
        knee_r_bias=Vector((-0.20, -0.34, -0.12)),
        hand_l_tgt=Vector(( 0.118, -0.258, 0.450)),
        elbow_l_off=Vector(( 0.26,  0.08, -0.08)),
        hand_aim_l=Vector(( 0.10, -0.88, -0.46)),
        palm_l=Vector((-0.88, -0.26, -0.38)),
        hand_curl_l=0.78, hand_spread_l=0.18, grip_l='garter_grip',
        hand_r_tgt=Vector((-0.118, -0.258, 0.450)),
        elbow_r_off=Vector((-0.26,  0.08, -0.08)),
        hand_aim_r=Vector((-0.10, -0.88, -0.46)),
        palm_r=Vector(( 0.88, -0.26, -0.38)),
        hand_curl_r=0.78, hand_spread_r=0.18, grip_r='garter_grip',
        pouch_out_deg=14.0, pouch_back_deg=4.0,
        skirt_billow=10.0, skirt_swish_yaw=-4.0,
        skirt_wave_phase=1.2, skirt_wave_amp=2.6,
    )

    # EXPLOSIVE WIDE DOUBLE-ARM SNAP PINNING THE CHINESE GARTER ACROSS THE CORRIDOR! (Peak f16 -> u=0.484, Panel 5!)
    snap_wide = dict(
        pelvis_dx=0.010, pelvis_dy=-0.016, pelvis_dz=-0.110,
        pelvis_pitch=-16.0, pelvis_roll=-3.0, pelvis_yaw=6.0,
        spine_pitch=-16.0, spine_roll=3.0, spine_yaw=-6.0,
        head_pitch=22.0, head_roll=-8.0, head_yaw=4.0,      # mischievous proud glance forward!
        clav_lift_l=10.0, clav_lift_r=10.0, clav_fwd_l=6.0, clav_fwd_r=6.0,
        foot_l_xy=( 0.150, -0.106),
        foot_r_xy=(-0.154,  0.148),
        foot_l_z=0.0, foot_r_z=0.028,
        foot_l_pitch=0.0, foot_r_pitch=-22.0,
        foot_l_yaw=14.0, foot_r_yaw=-16.0,
        ball_l_flat=False, ball_r_flat=True,
        knee_l_bias=Vector(( 0.22, -0.44, -0.02)),
        knee_r_bias=Vector((-0.20, -0.34, -0.12)),
        # BOTH ARMS SNAPPED WIDE APART (~0.65 m span!) pinning the taut rainbow garter cleanly below waist & ahead of knees!
        hand_l_tgt=Vector(( 0.324, -0.262, 0.414)),
        elbow_l_off=Vector(( 0.26,  0.12, -0.02)),
        hand_aim_l=Vector(( 0.74, -0.56, -0.36)),
        palm_l=Vector((-0.24, -0.84, -0.48)),
        hand_curl_l=0.76, hand_spread_l=0.20, grip_l='garter_grip',
        hand_r_tgt=Vector((-0.324, -0.262, 0.414)),
        elbow_r_off=Vector((-0.26,  0.12, -0.02)),
        hand_aim_r=Vector((-0.74, -0.56, -0.36)),
        palm_r=Vector(( 0.24, -0.84, -0.48)),
        hand_curl_r=0.76, hand_spread_r=0.20, grip_r='garter_grip',
        pouch_out_deg=16.0, pouch_back_deg=4.0,
        skirt_billow=12.5, skirt_swish_yaw=6.0,
        skirt_wave_phase=3.0, skirt_wave_amp=3.4,
        skirt_wind_xy=(0.0, 3.5),
    )

    if u < 0.36:
        # Nimble dip into graceful low lunge / half-kneel (f1..f12)
        s = smoothstep(u / 0.36)
        res = blend_pose_dicts(hold0, lunge_coil, s)
        # Light forward left-foot stride arc landing flat cleanly!
        res["foot_l_z"] = 0.032 * math.sin(s * math.pi)
        return res
    elif u < 0.50:
        # SNAPS BOTH ARMS WIDE APART pinning both ends of the Chinese Garter! (f13..f16; Panel 5 at f16 => u=0.484!)
        s = ease_out_cubic((u - 0.36) / 0.14)
        return blend_pose_dicts(lunge_coil, snap_wide, s)
    elif u < 0.62:
        # Crisp pinned snap hold with juicy elastic rubber-band recoil bounce (f16..f20)
        s = (u - 0.50) / 0.12
        res = dict(snap_wide)
        pulse = math.sin(s * math.pi)
        res["hand_l_tgt"] = snap_wide["hand_l_tgt"] + Vector(( 0.016 * pulse, 0.0, -0.008 * pulse))
        res["hand_r_tgt"] = snap_wide["hand_r_tgt"] + Vector((-0.016 * pulse, 0.0, -0.008 * pulse))
        return res
    else:
        # Springs lightly back upright into sassy ready stance! (f20..f32)
        s = (u - 0.62) / 0.38
        res = blend_pose_dicts(snap_wide, ready, ease_out_cubic(s))
        res["grip_l"] = 'grace'
        res["grip_r"] = 'grace'
        # Lively knee rebound overshoot + light skirt swish (soles strictly grounded flat!)
        res["pelvis_dz"] = min(-0.022, res["pelvis_dz"] + 0.018 * math.sin(s * math.pi))
        # Ensure right sandal levels flat BEFORE heel drops to floor!
        res["foot_r_pitch"] = lerp(-22.0, 0.0, smoothstep(min(1.0, s * 1.9)))
        res["foot_r_z"] = lerp(0.028, 0.0, smoothstep(s))
        res["ball_r_flat"] = s < 0.35
        return res


# ===========================================================================
# SHARED TARGET CLIP (Portable across ALL 12 Canonical Youngstars!)
# Skirt-safe (C05_Oriang, C07_Kikay, C01_Narda) & pouch_swing-safe!
# ===========================================================================
def eval_target_garter_tripped(u):
    """
    10. AN_C07_Kikay_Target_Garter_Tripped (1..32, SEAMLESS LOOP f1 == f32, proportional=True!):
    Comical tight-ankled rubber-band-tangled hobble-stumble trying to shake Kikay's Chinese Garter
    off their shins while slowed for 2.0 s!
      - Ankles held comically close together (~0.19m apart, zero shoe-to-shoe clipping!)
      - Alternating hop-tug on right shin (f5..f14, QA Panel 6 at f10!) and left shin (f21..f30),
        with the opposite foot ALWAYS planted flat at Z=0.000m for rock-solid grounding!
      - Wild comical arms-wide tightrope flailing & startled glances down at their tangled ankles!
      - 100% safe for skirted girls (Oriang, Kikay, Narda) AND boys (Paeng, Inggo, Jopay)!
    (QA PANEL 6 at f10 -> u = 9/31 ~ 0.290!)
    """
    w  = u * 2.0 * math.pi
    s1 = math.sin(w)
    c1 = math.cos(w)
    s2 = math.sin(2.0 * w)
    c2 = math.cos(2.0 * w)

    # Alternating shin-shake waves:
    # At f10 (u=9/31=0.290, w=1.82 rad): s1 = +0.97 -> RIGHT foot tugs/shakes against elastic while LEFT foot plants flat!
    # At f25 (u=24/31=0.774, w=4.86 rad): s1 = -0.99 -> LEFT foot tugs/shakes against elastic while RIGHT foot plants flat!
    r_shake = max(0.0,  s1)
    l_shake = max(0.0, -s1)
    # Smooth squared-sine envelope so foot lifts/lands with silky zero-slope contact!
    r_lift = r_shake * r_shake
    l_lift = l_shake * l_shake
    # High-frequency elastic tug-back shudder as taut Chinese Garter snaps ankle back mid-step!
    r_wiggle = r_lift * math.sin(4.0 * w)
    l_wiggle = l_lift * math.sin(4.0 * w)

    # Comical tight-ankled stance (close enough to visibly look bound by elastic, wide enough for ZERO foot clip!)
    fl_x =  0.094 + 0.014 * l_lift + 0.010 * l_wiggle
    fr_x = -0.094 - 0.014 * r_lift - 0.010 * r_wiggle
    fl_y = -0.010 - 0.056 * l_lift + 0.022 * r_lift + 0.014 * l_wiggle
    fr_y = -0.010 - 0.056 * r_lift + 0.022 * l_lift + 0.014 * r_wiggle

    # Vertical foot lift: strictly 0.000m on planted foot; comical elastic-tug lift on shaking foot!
    fl_z = 0.058 * l_lift
    fr_z = 0.058 * r_lift
    fl_pitch = -18.0 * l_lift
    fr_pitch = -18.0 * r_lift

    # Bouncy off-balance pelvis drop & tightrope sway!
    bob = 0.5 - 0.5 * c2
    pel_dx = 0.032 * s1                     # shifts weight onto planted left foot when right foot tugs!
    pel_dy = -0.012 + 0.016 * c2
    pel_dz = -0.072 - 0.024 * bob

    # Comical wide tightrope balance arms (strictly |X| >= 0.255m -> ZERO torso/skirt/wrist twist!)
    hl_tgt = Vector(( 0.268 + 0.020 * s1, -0.142 + 0.048 * c1, 0.652 + 0.096 * s1))
    hr_tgt = Vector((-0.268 + 0.020 * s1, -0.142 - 0.048 * c1, 0.652 - 0.096 * s1))

    return dict(
        proportional=True,
        pelvis_dx=pel_dx,
        pelvis_dy=pel_dy,
        pelvis_dz=pel_dz,
        pelvis_pitch=-11.0 - 4.0 * bob,
        pelvis_roll=-8.5 * s1,
        pelvis_yaw=-10.0 * s1,
        spine_pitch=-16.0 - 4.0 * bob,      # stumbling forward looking frantically at bound shins!
        spine_roll=11.0 * s1,
        spine_yaw=-12.0 * s1,
        head_pitch=-10.0 - 3.0 * bob,       # peeking down in comical dismay at the tangled garter!
        head_roll=12.0 * s1,
        head_yaw=-14.0 * s1,
        clav_lift_l=18.0 + 9.0 * s1,
        clav_lift_r=18.0 - 9.0 * s1,
        clav_fwd_l=4.0 + 6.0 * c1,
        clav_fwd_r=4.0 - 6.0 * c1,
        foot_l_xy=(fl_x, fl_y),
        foot_r_xy=(fr_x, fr_y),
        foot_l_z=fl_z,
        foot_r_z=fr_z,
        foot_l_pitch=fl_pitch,
        foot_r_pitch=fr_pitch,
        foot_l_yaw=4.0 - 8.0 * l_lift,      # pigeon-toed elastic pinch!
        foot_r_yaw=-4.0 + 8.0 * r_lift,
        ball_l_flat=False, ball_r_flat=False,
        # Knees cleanly forward with slight cute pinched-in stumble angle (zero knee-to-knee clipping!)
        knee_l_bias=Vector(( 0.11, -0.42, -0.02 + 0.04 * l_lift)),
        knee_r_bias=Vector((-0.11, -0.42, -0.02 + 0.04 * r_lift)),
        hand_l_tgt=hl_tgt,
        elbow_l_off=Vector(( 0.28,  0.14 - 0.04 * c1, -0.14)),
        hand_aim_l=Vector(( 0.78, -0.34 + 0.18 * c1,  0.42 * s1)).normalized(),
        palm_l=Vector((-0.24, -0.64, -0.72)).normalized(),
        hand_curl_l=0.05, hand_spread_l=0.96, grip_l='open',
        hand_r_tgt=hr_tgt,
        elbow_r_off=Vector((-0.28,  0.14 + 0.04 * c1, -0.14)),
        hand_aim_r=Vector((-0.78, -0.34 - 0.18 * c1, -0.42 * s1)).normalized(),
        palm_r=Vector(( 0.24, -0.64, -0.72)).normalized(),
        hand_curl_r=0.05, hand_spread_r=0.96, grip_r='open',
        blink_l=0.30 * bob, blink_r=0.30 * bob,
        pouch_out_deg=11.0 + 3.5 * bob, pouch_back_deg=4.0 * c2,
        skirt_billow=13.0 + 3.0 * bob,
        skirt_swish_yaw=10.5 * s1,
        skirt_wave_phase=w, skirt_wave_amp=4.2,
        skirt_wind_xy=(3.5 * s1, 3.0 * c2),
    )


# ---------------------------------------------------------------------------
# Clip Registries & Exportable Evaluator Getters (for Unity multi-kid exporter!)
# Tuple: (action_name, n_frames, eval_fn, is_loop, check_all_frames_grounded)
# ---------------------------------------------------------------------------
KIKAY_CLIPS = [
    ("AN_C07_Kikay_Pog_Equip",        22, eval_pog_equip,        False, True),
    ("AN_C07_Kikay_Pog_HoldLoop",     48, eval_pog_hold_loop,    True,  True),
    ("AN_C07_Kikay_Pog_FlipCast",     28, eval_pog_flip_cast,    False, True),
    ("AN_C07_Kikay_Plane_Equip",      22, eval_plane_equip,      False, True),
    ("AN_C07_Kikay_Plane_HoldLoop",   48, eval_plane_hold_loop,  True,  True),
    ("AN_C07_Kikay_Plane_Throw",      30, eval_plane_throw,      False, True),
    ("AN_C07_Kikay_Garter_Equip",     22, eval_garter_equip,     False, True),
    ("AN_C07_Kikay_Garter_HoldLoop",  48, eval_garter_hold_loop, True,  True),
    ("AN_C07_Kikay_Garter_PlantCast", 32, eval_garter_plant_cast,False, True),
]

TARGET_CLIPS = [
    ("AN_C07_Kikay_Target_Garter_Tripped", 32, eval_target_garter_tripped, True, True),
]


def get_kikay_action_evaluators():
    """Return {action_name: (n_frames, eval_fn, is_loop)} for all 9 C07_Kikay hero skill clips."""
    return {name: (n_f, fn, loop) for name, n_f, fn, loop, _ in KIKAY_CLIPS}


def get_shared_target_evaluators():
    """Return {action_name: (n_frames, eval_fn, is_loop)} for shared target clips portable to all 12 Youngstars."""
    return {name: (n_f, fn, loop) for name, n_f, fn, loop, _ in TARGET_CLIPS}


# ---------------------------------------------------------------------------
# Baking + Programmatic Self-QA Engine (Incl. Skirt-vs-Thigh Clearance Audit!)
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
    """Return (skirt_indices, thigh_indices) from vertex groups for programmatic skirt-clip audit."""
    if mesh is None or not mesh.vertex_groups:
        return [], []
    vg_names = {vg.index: vg.name for vg in mesh.vertex_groups}
    skirt_idx = []
    thigh_idx = []
    for v in mesh.data.vertices:
        sk_w = sum(g.weight for g in v.groups if vg_names[g.group].startswith("skirt_"))
        th_w = sum(g.weight for g in v.groups if vg_names[g.group].startswith("thigh_"))
        if sk_w > 0.40:
            skirt_idx.append(v.index)
        elif th_w > 0.60 and sk_w < 0.05:
            thigh_idx.append(v.index)
    return skirt_idx, thigh_idx


def _measure_skirt_clearance(arm, mesh, eval_mesh, skirt_idx, thigh_idx):
    """
    Estimate worst radial penetration (negative = thigh poking outside skirt envelope)
    inside the skirt's active vertical band. Positive values mean crisp outward skirt clearance!
    """
    if not skirt_idx or not thigh_idx:
        return None
    mw = mesh.matrix_world
    pel_xy = (arm.matrix_world @ arm.pose.bones["pelvis"].head).xy
    sk_pts = [mw @ eval_mesh.vertices[i].co for i in skirt_idx]
    sk_z_min = min(p.z for p in sk_pts) + 0.015
    sk_z_max = max(p.z for p in sk_pts) - 0.012
    if sk_z_max <= sk_z_min:
        return None

    # Build angular/vertical skirt radius lookup (16 azimuth bins)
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
    max_skirt_seg_deg = 0.0
    min_skirt_clear_m = None

    sample_frames = sorted(set([1, n_frames] + list(range(1, n_frames + 1, 2))))
    for f in sample_frames:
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

        u = (f - 1) / float(max(1, n_frames - 1))
        params = eval_fn(u)
        dg = bpy.context.evaluated_depsgraph_get()
        ev = mesh.evaluated_get(dg)
        em = ev.to_mesh()
        min_z = min((mesh.matrix_world @ v.co).z for v in em.vertices)
        clr = _measure_skirt_clearance(arm, mesh, em, skirt_idx, thigh_idx)
        if clr is not None:
            min_skirt_clear_m = clr if min_skirt_clear_m is None else min(min_skirt_clear_m, clr)
        ev.to_mesh_clear()

        if min_z < worst_floor_pen:
            worst_floor_pen = min_z

        is_flat_stand = (
            (params.get("foot_l_z", 0.0) <= 0.008 and abs(params.get("foot_l_pitch", 0.0)) < 18.0)
            or (params.get("foot_r_z", 0.0) <= 0.008 and abs(params.get("foot_r_pitch", 0.0)) < 18.0)
        )
        if check_all_grounded or is_flat_stand:
            standing_min_z_err = max(standing_min_z_err, abs(min_z))

    arm.location = saved_loc
    bpy.context.view_layer.update()

    skirt_str = f" | skSeg={max_skirt_seg_deg:4.1f}d" if max_skirt_seg_deg > 0.0 else ""
    if min_skirt_clear_m is not None:
        skirt_str += f" | skClr={min_skirt_clear_m*1000.0:+5.1f}mm"
    print(
        f"  [QA] {action_name:44s} | {n_frames:2d}f | sc={scale_fc} | seam={seam_max:.6f}m | "
        f"wrTw={max_wrist_twist_deg:4.1f}d | elbMax={max_elbow_angle_deg:5.1f}d | "
        f"knee=[{min_knee_bend_deg:5.1f},{max_knee_angle_deg:5.1f}]d | "
        f"sole={standing_min_z_err:.4f}m | minZ={worst_floor_pen:+.4f}m{skirt_str}"
    )
    assert scale_fc == 0, f"FAIL: {action_name} has {scale_fc} .scale fcurves!"
    if is_loop:
        assert seam_max < 1e-4, f"FAIL: {action_name} loop seam {seam_max:.6f}m >= 1e-4!"
    assert max_wrist_twist_deg <= 68.0, f"FAIL: {action_name} wrist twist {max_wrist_twist_deg:.1f}d > 68d!"
    assert standing_min_z_err <= 0.012, f"FAIL: {action_name} standing sole err {standing_min_z_err:.4f}m > 0.012m!"
    assert worst_floor_pen >= -0.008, f"FAIL: {action_name} floor penetration {worst_floor_pen:+.4f}m < -0.008m!"
    assert max_knee_angle_deg < 179.0, f"FAIL: {action_name} knee hyperextension {max_knee_angle_deg:.1f}d!"
    assert max_elbow_angle_deg < 179.0, f"FAIL: {action_name} elbow hyperextension {max_elbow_angle_deg:.1f}d!"
    if max_skirt_seg_deg > 0.0:
        assert max_skirt_seg_deg <= 42.0, f"FAIL: {action_name} skirt segment angle {max_skirt_seg_deg:.1f}d > 42d!"

    return dict(
        action=action_name, frames=n_frames, scale_fcurves=scale_fc,
        seam_m=round(seam_max, 6), max_wrist_twist_deg=round(max_wrist_twist_deg, 1),
        max_elbow_angle_deg=round(max_elbow_angle_deg, 1),
        min_knee_angle_deg=round(min_knee_bend_deg, 1), max_knee_angle_deg=round(max_knee_angle_deg, 1),
        standing_min_z_err=round(standing_min_z_err, 4), worst_floor_pen=round(worst_floor_pen, 4),
        max_skirt_seg_deg=round(max_skirt_seg_deg, 1),
        min_skirt_clear_mm=round(min_skirt_clear_m * 1000.0, 1) if min_skirt_clear_m is not None else None,
    )


# ---------------------------------------------------------------------------
# Stylized Showcase Props for Kikay QA Contact Sheet (COL_Props_Kikay)
# 1. Holographic Collectible Pog Disc (Pogs)
# 2. Ribbon-Trimmed Folded Eroplanong Papel (Paper Airplane)
# 3. Rainbow Braided Rubber-Band Chinese Garter (Stretched + Ankle Tangle)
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


def make_principled_mat(name, base_color, roughness=0.45, metallic=0.0, coat=0.0, emission_color=None, emission_strength=0.0):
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
    if emission_color is not None and emission_strength > 0.0 and "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = (*emission_color, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def build_holographic_pog(col_props):
    """Build Kikay's glossy collectible holographic Pog disc (magenta rim, metallic gold/cyan star face!)."""
    mat_rim  = make_principled_mat("MAT_Pog_MagentaRim", (0.94, 0.16, 0.56), roughness=0.20, metallic=0.25, coat=0.90)
    mat_holo = make_principled_mat("MAT_Pog_HoloFace",   (0.98, 0.80, 0.20), roughness=0.14, metallic=0.72, coat=1.00,
                                   emission_color=(1.0, 0.72, 0.90), emission_strength=0.22)
    mat_star = make_principled_mat("MAT_Pog_CyanStar",   (0.18, 0.88, 0.96), roughness=0.15, metallic=0.60, coat=0.95)

    root = bpy.data.objects.new("PROP_Pog_Root", None)
    root.empty_display_type = 'PLAIN_AXES'
    root.empty_display_size = 0.03
    link_exclusively(root, col_props)

    rad = POG_DIAMETER * 0.5
    # Disc body lying in XZ plane so it stands upright cleanly on her thumb/index!
    bm = bmesh.new()
    rot_x = Euler((deg(90.0), 0.0, 0.0), 'XYZ').to_matrix().to_4x4()
    bmesh.ops.create_cone(
        bm, cap_ends=True, cap_tris=False, segments=28,
        radius1=rad, radius2=rad, depth=POG_THICKNESS,
        matrix=rot_x,
    )
    for f in bm.faces:
        f.smooth = True
        f.material_index = 1 if abs(f.normal.y) > 0.7 else 0
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me_d = bpy.data.meshes.new("SM_Prop_Pog_Disc")
    bm.to_mesh(me_d)
    bm.free()
    me_d.materials.append(mat_rim)
    me_d.materials.append(mat_holo)
    ob_d = bpy.data.objects.new("SM_Prop_Pog_Disc", me_d)
    link_exclusively(ob_d, col_props)
    ob_d.parent = root

    # Raised 5-point holographic star emblem on both faces
    bm = bmesh.new()
    for sy in (-1.0, 1.0):
        y_off = sy * (POG_THICKNESS * 0.52)
        c_v = bm.verts.new((0.0, y_off + sy * 1.1 * MM, 0.0))
        ring = []
        for k in range(10):
            a = k * math.pi / 5.0 + math.pi * 0.5
            rr = rad * (0.64 if k % 2 == 0 else 0.28)
            ring.append(bm.verts.new((rr * math.cos(a), y_off, rr * math.sin(a))))
        for k in range(10):
            nk = (k + 1) % 10
            if sy > 0:
                bm.faces.new((c_v, ring[k], ring[nk]))
            else:
                bm.faces.new((c_v, ring[nk], ring[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me_s = bpy.data.meshes.new("SM_Prop_Pog_Star")
    bm.to_mesh(me_s)
    bm.free()
    me_s.materials.append(mat_star)
    ob_s = bpy.data.objects.new("SM_Prop_Pog_Star", me_s)
    link_exclusively(ob_s, col_props)
    ob_s.parent = root

    return root


def build_eroplanong_papel(col_props):
    """Build Kikay's crisp ribbon-trimmed folded paper dart airplane (+Y nose -> rotated -Y downrange!)."""
    mat_paper  = make_principled_mat("MAT_Plane_PaperCream", (0.98, 0.96, 0.92), roughness=0.58)
    mat_stripe = make_principled_mat("MAT_Plane_PinkStripe", (0.95, 0.24, 0.48), roughness=0.42, coat=0.25)
    mat_ribbon = make_principled_mat("MAT_Plane_RedRibbon",  (0.92, 0.14, 0.22), roughness=0.36, coat=0.35)

    pivot = bpy.data.objects.new("PROP_Plane_Pivot", None)
    pivot.empty_display_type = 'PLAIN_AXES'
    pivot.empty_display_size = 0.04
    link_exclusively(pivot, col_props)

    # Folded paper dart: nose at +Y (PLANE_LEN*0.58), tail at -Y (-PLANE_LEN*0.42), grip keel at origin!
    bm = bmesh.new()
    y_nose = PLANE_LEN * 0.58
    y_tail = -PLANE_LEN * 0.42
    half_s = PLANE_SPAN * 0.5
    thick  = 2.6 * MM

    # Build clean solidified dart wings + center keel fold
    pts_top = [
        ( 0.0,            y_nose,  0.008),       # 0 nose
        ( half_s,         y_tail,  0.022),       # 1 left wingtip
        ( 0.014,          y_tail,  0.010),       # 2 left crease
        ( 0.0,            y_tail, -PLANE_KEEL_H),# 3 keel bottom
        (-0.014,          y_tail,  0.010),       # 4 right crease
        (-half_s,         y_tail,  0.022),       # 5 right wingtip
    ]
    v_top = [bm.verts.new(p) for p in pts_top]
    v_bot = [bm.verts.new((p[0], p[1], p[2] - thick)) for p in pts_top]
    tris = [(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 5)]
    for i0, i1, i2 in tris:
        bm.faces.new((v_top[i0], v_top[i1], v_top[i2]))
        bm.faces.new((v_bot[i0], v_bot[i2], v_bot[i1]))
    # Rim edge strips
    perimeter = [0, 1, 2, 3, 4, 5, 0]
    for k in range(len(perimeter) - 1):
        a, b = perimeter[k], perimeter[k + 1]
        bm.faces.new((v_top[a], v_bot[a], v_bot[b], v_top[b]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me_p = bpy.data.meshes.new("SM_Prop_PaperPlane")
    bm.to_mesh(me_p)
    bm.free()
    me_p.materials.append(mat_paper)
    ob_p = bpy.data.objects.new("SM_Prop_PaperPlane", me_p)
    link_exclusively(ob_p, col_props)
    ob_p.parent = pivot

    # Cute pink wing trim stripes along both wing edges
    bm = bmesh.new()
    for sx in (-1.0, 1.0):
        p0 = Vector((sx * 0.006, y_nose - 0.016, 0.011))
        p1 = Vector((sx * (half_s * 0.88), y_tail + 0.006, 0.023))
        dv = p1 - p0
        mid = (p0 + p1) * 0.5
        q = Vector((0, 1, 0)).rotation_difference(dv.normalized())
        bmesh.ops.create_cube(
            bm, size=1.0,
            matrix=Matrix.Translation(mid) @ q.to_matrix().to_4x4() @ Matrix.Diagonal((9.0 * MM, dv.length, 2.2 * MM, 1.0))
        )
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me_st = bpy.data.meshes.new("SM_Prop_PaperPlane_Trim")
    bm.to_mesh(me_st)
    bm.free()
    me_st.materials.append(mat_stripe)
    ob_st = bpy.data.objects.new("SM_Prop_PaperPlane_Trim", me_st)
    link_exclusively(ob_st, col_props)
    ob_st.parent = pivot

    # Cute trailing red ribbon streamers fluttering off the paper plane's tail!
    bm = bmesh.new()
    for idx_r, (sx, z_ph) in enumerate([(-1.0, 0.0), (1.0, 1.4)]):
        n_s = 10
        w_rib = 8.0 * MM
        prev_l = prev_r = None
        for k in range(n_s):
            t = k / float(n_s - 1)
            yy = y_tail - t * 0.105
            xx = sx * (0.010 + 0.014 * t + 0.008 * math.sin(t * 5.0 + z_ph))
            zz = 0.005 - 0.012 * t + 0.008 * math.cos(t * 4.5 + z_ph)
            vl = bm.verts.new((xx - w_rib * 0.5, yy, zz + 1.0 * MM))
            vr = bm.verts.new((xx + w_rib * 0.5, yy, zz - 1.0 * MM))
            if prev_l is not None:
                f = bm.faces.new((prev_l, prev_r, vr, vl))
                f.smooth = True
            prev_l, prev_r = vl, vr
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me_rb = bpy.data.meshes.new("SM_Prop_PaperPlane_Ribbons")
    bm.to_mesh(me_rb)
    bm.free()
    me_rb.materials.append(mat_ribbon)
    ob_rb = bpy.data.objects.new("SM_Prop_PaperPlane_Ribbons", me_rb)
    link_exclusively(ob_rb, col_props)
    ob_rb.parent = pivot

    return pivot


def build_chinese_garter_props(col_props):
    """
    Build two rainbow braided Filipino Chinese Garter props:
      1. Stretched taut chain (unit length along local X in [-0.5, +0.5], dynamically spanned hand-to-hand!)
      2. Tangled ankle coil (wrapped snugly around witness C06_Paeng's ankles in Panel 6!)
    """
    palette = [
        make_principled_mat("MAT_Garter_HotPink", (0.98, 0.18, 0.54), roughness=0.46),
        make_principled_mat("MAT_Garter_SunYel",  (0.99, 0.84, 0.10), roughness=0.46),
        make_principled_mat("MAT_Garter_Aqua",    (0.10, 0.84, 0.88), roughness=0.46),
        make_principled_mat("MAT_Garter_Lime",    (0.46, 0.90, 0.16), roughness=0.46),
    ]

    # 1. Stretched braided rubber-band chain (centered along X in [-0.5, +0.5])
    stretch_root = bpy.data.objects.new("PROP_Garter_Stretch_Root", None)
    stretch_root.empty_display_type = 'PLAIN_AXES'
    stretch_root.empty_display_size = 0.04
    link_exclusively(stretch_root, col_props)

    bm = bmesh.new()
    n_links = 18
    rot_y = Euler((0.0, deg(90.0), 0.0), 'XYZ').to_matrix().to_4x4()
    for i in range(n_links):
        x0 = -0.47 + (0.94 * i / max(1, n_links - 1))
        for strand in (-1.0, 1.0):
            phase = i * 0.95 + (0.0 if strand > 0 else math.pi)
            yy = 0.005 * math.sin(phase)
            zz = 0.005 * math.cos(phase)
            ret = bmesh.ops.create_cone(
                bm, cap_ends=True, cap_tris=False, segments=8,
                radius1=GARTER_BAND_RAD, radius2=GARTER_BAND_RAD, depth=0.068,
                matrix=Matrix.Translation((x0, yy, zz)) @ rot_y,
            )
            mat_i = (i + (0 if strand > 0 else 2)) % len(palette)
            for v in ret["verts"]:
                for f in v.link_faces:
                    f.material_index = mat_i
                    f.smooth = True
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me_gs = bpy.data.meshes.new("SM_Prop_Garter_Stretched")
    bm.to_mesh(me_gs)
    bm.free()
    for m in palette:
        me_gs.materials.append(m)
    ob_gs = bpy.data.objects.new("SM_Prop_Garter_Stretched", me_gs)
    link_exclusively(ob_gs, col_props)
    ob_gs.parent = stretch_root

    # 2. Tangled figure-8 rainbow rubber-band loops around witness ankles (local X spans [-0.145, +0.145])
    tangle_root = bpy.data.objects.new("PROP_Garter_Tangle_Root", None)
    tangle_root.empty_display_type = 'PLAIN_AXES'
    tangle_root.empty_display_size = 0.04
    link_exclusively(tangle_root, col_props)

    bm = bmesh.new()
    # 3 slanted oval/figure-8 tangled rubber-band loops encircling both shins snugly!
    loop_specs = [
        (0.000,  0.128, 0.054,  8.0, -10.0),
        (0.024,  0.124, 0.052, -12.0, 14.0),
        (-0.020, 0.126, 0.054,  14.0,  8.0),
    ]
    n_seg = 28
    for l_idx, (z_off, rx, ry, tilt_x, tilt_y) in enumerate(loop_specs):
        q_t = Euler((deg(tilt_x), deg(tilt_y), 0.0), 'XYZ').to_matrix()
        pts = []
        for k in range(n_seg):
            a = 2.0 * math.pi * k / n_seg
            # Subtle waist pinch in center so it hugs both ankles like a stretched band!
            pinch = 1.0 - 0.24 * (math.sin(a) ** 2)
            p = q_t @ Vector((rx * math.cos(a), ry * math.sin(a) * pinch, 0.0)) + Vector((0.0, 0.0, z_off))
            pts.append(p)
        for k in range(n_seg):
            p0 = pts[k]
            p1 = pts[(k + 1) % n_seg]
            dv = p1 - p0
            mid = (p0 + p1) * 0.5
            q = Vector((0, 0, 1)).rotation_difference(dv.normalized())
            ret = bmesh.ops.create_cone(
                bm, cap_ends=True, cap_tris=False, segments=8,
                radius1=5.4 * MM, radius2=5.4 * MM, depth=dv.length * 1.12,
                matrix=Matrix.Translation(mid) @ q.to_matrix().to_4x4(),
            )
            mat_i = (k // 2 + l_idx) % len(palette)
            for v in ret["verts"]:
                for f in v.link_faces:
                    f.material_index = mat_i
                    f.smooth = True
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me_gt = bpy.data.meshes.new("SM_Prop_Garter_Tangled")
    bm.to_mesh(me_gt)
    bm.free()
    for m in palette:
        me_gt.materials.append(m)
    ob_gt = bpy.data.objects.new("SM_Prop_Garter_Tangled", me_gt)
    link_exclusively(ob_gt, col_props)
    ob_gt.parent = tangle_root

    return stretch_root, tangle_root


def set_hierarchy_visible(root_obj, visible):
    root_obj.hide_viewport = not visible
    root_obj.hide_render = not visible
    for ch in root_obj.children:
        set_hierarchy_visible(ch, visible)


def place_pog_on_thumb(pog_root, arm, airborne=False):
    pb = arm.pose.bones["hand_r"]
    hm = arm.matrix_world @ pb.matrix
    hand_o = hm.translation
    hand_y = hm.to_3x3().col[1].normalized()
    if airborne:
        # Launched cleanly high & slightly forward above Kikay's flicked right thumb, facing camera boldly!
        pog_root.location = hand_o + hand_y * 0.055 + Vector((0.022, -0.042, 0.092))
        pog_root.rotation_euler = Euler((deg(22.0), deg(-26.0), deg(28.0)), 'XYZ')
    else:
        # Balanced neatly upright atop Kikay's curled right thumb & index finger, angled boldly toward viewer!
        pog_root.location = hand_o + hand_y * 0.048 + Vector((0.010, -0.012, 0.030))
        pog_root.rotation_euler = Euler((deg(-10.0), deg(12.0), deg(32.0)), 'XYZ')


def place_plane_in_hand(pivot, arm, airborne=False):
    pb = arm.pose.bones["hand_r"]
    hm = arm.matrix_world @ pb.matrix
    hand_o = hm.translation
    hand_y = hm.to_3x3().col[1].normalized()
    if airborne:
        # Soaring cleanly just off her extended right fingertips downrange (-Y) with slight wing bank!
        pivot.location = hand_o + Vector((0.006, -0.215, 0.040))
        pivot.rotation_euler = Euler((deg(-10.0), deg(-14.0), deg(180.0)), 'XYZ')
    else:
        # Held neatly beside right ear/cheek pointing straight downrange (-Y) w/ subtle wing bank so wings read!
        pivot.location = hand_o + hand_y * 0.044 + Vector((-0.008, -0.022, 0.034))
        pivot.rotation_euler = Euler((deg(-8.0), deg(16.0), deg(180.0)), 'XYZ')


def place_stretched_garter_between_hands(g_root, arm):
    pb_l = arm.pose.bones["hand_l"]
    pb_r = arm.pose.bones["hand_r"]
    ml = arm.matrix_world @ pb_l.matrix
    mr = arm.matrix_world @ pb_r.matrix
    pl = ml.translation + ml.to_3x3().col[1].normalized() * 0.040
    pr = mr.translation + mr.to_3x3().col[1].normalized() * 0.040
    mid = (pl + pr) * 0.5
    span = pl - pr
    dist = max(0.10, span.length)
    q = Vector((1.0, 0.0, 0.0)).rotation_difference(span.normalized())
    g_root.location = mid
    g_root.rotation_euler = q.to_euler()
    g_root.scale = Vector((dist, 1.0, 1.0))


def place_tangled_garter_around_ankles(t_root, arm):
    pb_fl = arm.pose.bones["foot_l"]
    pb_fr = arm.pose.bones["foot_r"]
    pb_cl = arm.pose.bones["calf_l"]
    pb_cr = arm.pose.bones["calf_r"]
    pl = lerp_vec(arm.matrix_world @ pb_fl.head, arm.matrix_world @ pb_cl.head, 0.42)
    pr = lerp_vec(arm.matrix_world @ pb_fr.head, arm.matrix_world @ pb_cr.head, 0.42)
    mid = (pl + pr) * 0.5
    dx = pl - pr
    q = Vector((1.0, 0.0, 0.0)).rotation_difference(Vector((dx.x, dx.y, dx.z * 0.65)).normalized())
    t_root.location = mid
    t_root.rotation_euler = q.to_euler()
    # Scale gently to wrap snugly around both shins
    span_scale = clamp(dx.length / 0.195, 0.85, 1.25)
    t_root.scale = Vector((span_scale, 1.0, 1.0))


# ---------------------------------------------------------------------------
# Studio Barangay Sunlight Stage & EEVEE 2x3 QA Contact Sheet Renderer
# ---------------------------------------------------------------------------
def setup_studio_stage_and_lighting():
    col_stage = get_or_create_collection("COL_Stage_Lighting")

    old_floor = bpy.data.objects.get("SM_Showcase_Floor")
    if old_floor:
        bpy.data.objects.remove(old_floor, do_unlink=True)
    me = bpy.data.meshes.new("SM_Showcase_Floor")
    s = 9.0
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
    checker.inputs["Scale"].default_value = 34.0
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


# Crisp 5x7 uppercase/numeric bitmap font for zero-dependency panel labels on the contact sheet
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
    '/': ["00001","00010","00010","00100","01000","01000","10000"],
    ':': ["00000","00100","00100","00000","00100","00100","00000"],
    ' ': ["00000","00000","00000","00000","00000","00000","00000"],
}


def draw_label_bar(img_rgba, text, scale=2):
    """Overlay crisp dark header banner + bold white label text onto a bottom-up float32 RGBA panel."""
    h, w, _ = img_rgba.shape
    bar_h = 38
    bg = np.array([0.07, 0.09, 0.14, 1.0], dtype=np.float32)
    img_rgba[h - bar_h:h, :, :3] = img_rgba[h - bar_h:h, :, :3] * 0.22 + bg[:3] * 0.78
    img_rgba[h - bar_h:h, :, 3] = 1.0
    # Signature Kikay ribbon pink-gold accent border at bottom of header bar!
    img_rgba[h - bar_h:h - bar_h + 2, :, :3] = np.array([0.98, 0.36, 0.62], dtype=np.float32)

    s = text.upper()
    char_w = 6 * scale
    total_w = len(s) * char_w
    if total_w > w - 16:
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


def append_paeng_witness(col_target):
    """Append C06_Paeng at X = WITNESS_STAGE_X for visual Panel 6 garter-tripped hobble QA."""
    want = {"C06_Paeng_Armature", "C06_Paeng_LOD0", "SM_WaistRope_C06_Paeng_LOD0", "SOCKET_AmmoPouch_R", "SM_Prop_AmmoPouch_LOD0"}
    before = set(bpy.data.objects)
    with bpy.data.libraries.load(PAENG_BLEND, link=False) as (data_from, data_to):
        data_to.objects = [n for n in data_from.objects if n in want]
    new_objs = [o for o in bpy.data.objects if o not in before]
    for o in new_objs:
        link_exclusively(o, col_target)
        o.hide_viewport = False
        o.hide_render = False
    p_arm = next(o for o in new_objs if o.type == 'ARMATURE' and "C06_Paeng" in o.name)
    p_mesh = next(o for o in new_objs if o.type == 'MESH' and "C06_Paeng_LOD0" in o.name)
    p_arm.location = Vector((WITNESS_STAGE_X, 0.0, 0.0))
    p_arm.rotation_euler = Euler((0.0, 0.0, 0.0), 'XYZ')
    bpy.context.view_layer.update()
    return p_arm, p_mesh, new_objs


def render_qa_contact_sheet(kikay_arm, kikay_mesh, props_dict, out_png=QA_BRAIN_PNG):
    """Render sunlit 2x3 EEVEE QA contact sheet covering all 6 required hero & target frames."""
    col_stage = get_or_create_collection("COL_Stage_Lighting")
    col_wit   = get_or_create_collection("COL_Witness_Temp")
    wit_arm, wit_mesh, wit_objs = append_paeng_witness(col_wit)

    cam_data = bpy.data.cameras.new("CAM_Kikay_QA")
    cam_data.lens = 52.0
    cam_obj = bpy.data.objects.new("CAM_Kikay_QA", cam_data)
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

    pog_root    = props_dict["pog"]
    plane_piv   = props_dict["plane"]
    garter_str  = props_dict["garter_stretch"]
    garter_tng  = props_dict["garter_tangle"]

    # Bake temporary garter-tripped action onto witness C06_Paeng so depsgraph renders exact f10 pose cleanly!
    wit_bones = sorted(b.name for b in wit_arm.data.bones)
    tmp_wit_act = bake_canonical_action(wit_arm, wit_mesh, "_TMP_WITNESS_TRIP", 32, eval_target_garter_tripped, wit_bones)
    wit_arm.animation_data.action = tmp_wit_act

    # 6 required QA panels: (label, action_name, frame, cam_loc, cam_tgt, mode)
    panels = [
        ("1. Pog HoldLoop (f12)",        "AN_C07_Kikay_Pog_HoldLoop",    12, ( 0.88, -1.86, 0.76), ( 0.00, -0.05, 0.51), "pog_hold"),
        ("2. Pog FlipCast (f12)",        "AN_C07_Kikay_Pog_FlipCast",    12, ( 1.08, -1.96, 0.80), (-0.02, -0.06, 0.56), "pog_flip"),
        ("3. Plane HoldLoop (f12)",      "AN_C07_Kikay_Plane_HoldLoop",  12, (-0.98, -1.86, 0.90), (-0.04, -0.05, 0.52), "plane_hold"),
        ("4. Plane GlideThrow (f13)",    "AN_C07_Kikay_Plane_Throw",     13, ( 1.72, -1.48, 0.78), ( 0.00, -0.14, 0.48), "plane_throw"),
        ("5. Garter SnapPlant (f16)",    "AN_C07_Kikay_Garter_PlantCast",16, (-0.98, -1.84, 0.68), ( 0.00, -0.06, 0.45), "garter_snap"),
        ("6. Target Garter Tripped (f10)","AN_C07_Kikay_Target_Garter_Tripped", 10,
         (WITNESS_STAGE_X + 1.20, -1.88, 0.74), (WITNESS_STAGE_X, -0.02, 0.48), "target_trip"),
    ]

    tmp_dir = tempfile.mkdtemp(prefix="kikay_qa_")
    rendered_arrays = []

    lod_hide = (
        "C07_Kikay_LOD1", "C07_Kikay_LOD2",
        "SM_WaistRope_C07_Kikay_LOD1", "SM_WaistRope_C07_Kikay_LOD2",
        "SM_Prop_AmmoPouch_LOD1", "SM_Prop_AmmoPouch_LOD2",
    )

    for idx, (label, act_name, frame, cam_loc, cam_tgt, mode) in enumerate(panels):
        for p_obj in (pog_root, plane_piv, garter_str, garter_tng):
            set_hierarchy_visible(p_obj, False)

        is_target = (mode == "target_trip")
        for o in wit_objs:
            o.hide_viewport = not is_target
            o.hide_render = not is_target
        set_hierarchy_visible(kikay_arm, not is_target)
        for lod_n in lod_hide:
            ob_l = bpy.data.objects.get(lod_n)
            if ob_l:
                ob_l.hide_viewport = True
                ob_l.hide_render = True

        if is_target:
            wit_arm.animation_data.action = tmp_wit_act
            sk_w = bpy.data.actions.get("SK__TMP_WITNESS_TRIP")
            if sk_w and wit_mesh.data.shape_keys and wit_mesh.data.shape_keys.animation_data:
                wit_mesh.data.shape_keys.animation_data.action = sk_w
            sc.frame_set(frame)
            bpy.context.view_layer.update()
            place_tangled_garter_around_ankles(garter_tng, wit_arm)
            set_hierarchy_visible(garter_tng, True)
        else:
            kikay_arm.animation_data.action = bpy.data.actions[act_name]
            sk_act = bpy.data.actions.get(f"SK_{act_name}")
            if sk_act and kikay_mesh.data.shape_keys and kikay_mesh.data.shape_keys.animation_data:
                kikay_mesh.data.shape_keys.animation_data.action = sk_act
            sc.frame_set(frame)
            bpy.context.view_layer.update()

            if mode == "pog_hold":
                place_pog_on_thumb(pog_root, kikay_arm, airborne=False)
                set_hierarchy_visible(pog_root, True)
            elif mode == "pog_flip":
                place_pog_on_thumb(pog_root, kikay_arm, airborne=True)
                set_hierarchy_visible(pog_root, True)
            elif mode == "plane_hold":
                place_plane_in_hand(plane_piv, kikay_arm, airborne=False)
                set_hierarchy_visible(plane_piv, True)
            elif mode == "plane_throw":
                place_plane_in_hand(plane_piv, kikay_arm, airborne=True)
                set_hierarchy_visible(plane_piv, True)
            elif mode == "garter_snap":
                place_stretched_garter_between_hands(garter_str, kikay_arm)
                set_hierarchy_visible(garter_str, True)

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

    # Restore Kikay visibility cleanly
    set_hierarchy_visible(kikay_arm, True)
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
    im_s = bpy.data.images.new("Kikay_QA_Sheet", cols * pw, rows * ph, alpha=True)
    im_s.pixels.foreach_set(sheet.ravel())
    im_s.filepath_raw = out_png
    im_s.file_format = 'PNG'
    im_s.save()
    bpy.data.images.remove(im_s)
    # Mirror locally in C07_Kikay/ as well for parity with C06_Paeng
    if os.path.abspath(out_png) != os.path.abspath(QA_LOCAL_PNG):
        os.makedirs(os.path.dirname(QA_LOCAL_PNG), exist_ok=True)
        shutil.copy2(out_png, QA_LOCAL_PNG)
    print(f"[QA SHEET] Rendered 2x3 sunlit EEVEE contact sheet -> {out_png} ({cols*pw}x{rows*ph})")

    # Clean up temporary witness objects & actions so C07_Kikay_AllSkills_Animations.blend stays 100% pure Kikay!
    for act_rm in ("_TMP_WITNESS_TRIP", "SK__TMP_WITNESS_TRIP"):
        a = bpy.data.actions.get(act_rm)
        if a:
            bpy.data.actions.remove(a)
    for o in wit_objs:
        if o.name in bpy.data.objects:
            bpy.data.objects.remove(o, do_unlink=True)
    if col_wit.name in bpy.data.collections:
        bpy.data.collections.remove(col_wit)
    bpy.data.objects.remove(cam_obj, do_unlink=True)
    bpy.data.cameras.remove(cam_data)
    return out_png


def cross_check_shared_target_rigs():
    """Verify AN_C07_Kikay_Target_Garter_Tripped across extreme body & skirt rigs (12-kid portability!)."""
    print("\n--- Cross-Checking Shared Target Garter_Tripped Portability (Jopay, Oriang, Kikay, Paeng, Inggo) ---")
    test_rigs = [
        ("C04_Jopay",  JOPAY_BLEND),   # Shortest legs (useLg=0.357m)
        ("C05_Oriang", ORIANG_BLEND),  # Tallest legs (useLg=0.465m) + 25-bone 3-seg skirt + bag
        ("C07_Kikay",  KIKAY_BLEND),   # 98-bone 2-seg pleated skirt + tallest shoulders
        ("C06_Paeng",  PAENG_BLEND),   # Boy witness rig (81 canonical bones)
        ("C03_Inggo",  INGGO_BLEND),   # Reference canonical rig
    ]
    reports = {}
    t_name, t_frames, t_fn, t_loop, t_grounded = TARGET_CLIPS[0]
    for kid, blend_path in test_rigs:
        bpy.ops.wm.open_mainfile(filepath=blend_path)
        arm = bpy.data.objects[f"{kid}_Armature"]
        mesh = bpy.data.objects[f"{kid}_LOD0"]
        bones = sorted(b.name for b in arm.data.bones)
        tmp = f"_QA_{kid}_{t_name}"
        bake_canonical_action(arm, mesh, tmp, t_frames, t_fn, bones)
        reports[kid] = audit_action(arm, mesh, tmp, t_frames, t_loop, t_grounded, bones, t_fn)
    return reports


def run(render_qa=True, out_qa_png=QA_BRAIN_PNG):
    print("\n===========================================================================")
    print("  C07_KIKAY (SEEKER — POGS / EROPLANONG PAPEL / CHINESE GARTER) 10-CLIP SUITE")
    print("===========================================================================")

    # 1. Cross-check shared target clip across 5 Youngstar rigs FIRST
    portability_reports = cross_check_shared_target_rigs()

    # 2. Open C07_Kikay.blend cleanly
    bpy.ops.wm.open_mainfile(filepath=KIKAY_BLEND)
    bpy.context.scene.render.fps = FPS
    bpy.context.scene.render.fps_base = 1.0

    kikay_arm = bpy.data.objects["C07_Kikay_Armature"]
    kikay_mesh = bpy.data.objects["C07_Kikay_LOD0"]
    kikay_bones = sorted(b.name for b in kikay_arm.data.bones)
    print(f"\n[RIG] C07_Kikay_Armature loaded: {len(kikay_bones)} bones (81 canonical + 17 skirt bones)")
    assert len(kikay_bones) == 98, f"Expected 98 bones on C07_Kikay_Armature, got {len(kikay_bones)}"

    # Remove slingshot objects cleanly from skill showcase (leaving canonical armature, skirt & pouch untouched!)
    for rm_name in ("SM_Prop_Slingshot_LOD0", "SM_Prop_Slingshot_LOD1", "SM_Prop_Slingshot_LOD2", "ARM_Prop_Slingshot", "SOCKET_Slingshot_L"):
        ob = bpy.data.objects.get(rm_name)
        if ob:
            bpy.data.objects.remove(ob, do_unlink=True)

    # Hide LOD1/LOD2 character copies from showcase viewport clutter
    for lod_name in (
        "C07_Kikay_LOD1", "C07_Kikay_LOD2",
        "SM_WaistRope_C07_Kikay_LOD1", "SM_WaistRope_C07_Kikay_LOD2",
        "SM_Prop_AmmoPouch_LOD1", "SM_Prop_AmmoPouch_LOD2",
    ):
        ob = bpy.data.objects.get(lod_name)
        if ob:
            ob.hide_viewport = True
            ob.hide_render = True

    col_props = get_or_create_collection("COL_Props_Kikay")
    garter_str, garter_tng = build_chinese_garter_props(col_props)
    props_dict = {
        "pog":            build_holographic_pog(col_props),
        "plane":          build_eroplanong_papel(col_props),
        "garter_stretch": garter_str,
        "garter_tangle":  garter_tng,
    }
    setup_studio_stage_and_lighting()

    # 3. Bake & audit all 9 Kikay Hero Clips + 1 Shared Target Clip onto C07_Kikay_Armature (98 bones!)
    print("\n--- Baking & Auditing 9 C07_Kikay Hero Clips + 1 Shared Target Clip (98 bones) ---")
    qa_reports = []
    for name, n_frames, fn, is_loop, grounded in KIKAY_CLIPS + TARGET_CLIPS:
        bake_canonical_action(kikay_arm, kikay_mesh, name, n_frames, fn, kikay_bones)
        qa_reports.append(audit_action(kikay_arm, kikay_mesh, name, n_frames, is_loop, grounded, kikay_bones, fn))

    # 4. Render 2x3 sunlit EEVEE QA contact sheet
    qa_png = None
    if render_qa:
        qa_png = render_qa_contact_sheet(kikay_arm, kikay_mesh, props_dict, out_png=out_qa_png)

    # 5. Leave saved showcase blend cleanly posed at Pog_HoldLoop frame 12 (iconic sassy Seeker silhouette!)
    kikay_arm.animation_data.action = bpy.data.actions["AN_C07_Kikay_Pog_HoldLoop"]
    bpy.context.scene.frame_start = 1
    bpy.context.scene.frame_end = 48
    bpy.context.scene.frame_set(12)
    bpy.context.view_layer.update()

    place_pog_on_thumb(props_dict["pog"], kikay_arm, airborne=False)
    set_hierarchy_visible(props_dict["pog"], True)
    set_hierarchy_visible(props_dict["plane"], False)
    set_hierarchy_visible(props_dict["garter_stretch"], False)
    set_hierarchy_visible(props_dict["garter_tangle"], False)

    os.makedirs(os.path.dirname(OUT_BLEND), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
    print(f"\n[SUCCESS] Saved {OUT_BLEND} with ALL 10 clips (0 .scale fcurves, ALL QA PASSED)!")
    return {
        "blend": OUT_BLEND,
        "qa_png": qa_png,
        "clips": len(qa_reports),
        "qa": qa_reports,
        "portability": portability_reports,
    }


def render_from_saved_blend(blend_path=OUT_BLEND, out_qa_png=QA_BRAIN_PNG):
    """Open already-baked C07_Kikay_AllSkills_Animations.blend and render only the 2x3 sunlit EEVEE QA sheet."""
    bpy.ops.wm.open_mainfile(filepath=blend_path)
    kikay_arm  = bpy.data.objects["C07_Kikay_Armature"]
    kikay_mesh = bpy.data.objects["C07_Kikay_LOD0"]
    props_dict = {
        "pog":            bpy.data.objects["PROP_Pog_Root"],
        "plane":          bpy.data.objects["PROP_Plane_Pivot"],
        "garter_stretch": bpy.data.objects["PROP_Garter_Stretch_Root"],
        "garter_tangle":  bpy.data.objects["PROP_Garter_Tangle_Root"],
    }
    return render_qa_contact_sheet(kikay_arm, kikay_mesh, props_dict, out_png=out_qa_png)


if __name__ == "__main__":
    import sys
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out_qa = QA_BRAIN_PNG
    if "--out-qa" in argv:
        out_qa = argv[argv.index("--out-qa") + 1]
    if "--render-only" in argv:
        render_from_saved_blend(OUT_BLEND, out_qa_png=out_qa)
    elif "--bake-only" in argv:
        run(render_qa=False, out_qa_png=out_qa)
    else:
        run(render_qa=True, out_qa_png=out_qa)
