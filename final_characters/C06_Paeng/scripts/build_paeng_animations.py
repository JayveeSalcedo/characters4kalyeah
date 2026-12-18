"""
Hero #4: C06_Paeng (Defender — Gagamba / Tumbang Preso / Bahay-Bahayan) — Complete 10-Clip Game-Ready Animation Suite
Blender 5.3.0 | 30 fps | Canonical 81-Bone Rig Engine | ZERO .scale fcurves | Rest-Roll-Agnostic Auto-IK

Clips baked onto C06_Paeng_Armature (81 canonical bones incl. `pouch_swing`, saved in C06_Paeng_AllSkills_Animations.blend):
  Skill 1 — Gagamba (Matchbox + Tingting Fighting Spider Trap):
    1. AN_C06_Paeng_Gagamba_Equip         (1..24)  : Reaches to hip pocket, slides matchbox slightly open, leans curiously admiring spider
    2. AN_C06_Paeng_Gagamba_HoldLoop      (1..48)  : Seamless sneaky rascal crouch-ready cradling matchbox+tingting w/ cheeky glances
    3. AN_C06_Paeng_Gagamba_Place         (1..32)  : Authentic low Filipino squat setting matchbox+tingting flat (Z~0.08m), cheeky index tap, spring up
  Skill 2 — Tsinelas (Tumbang Preso Spartan Slipper Whip):
    4. AN_C06_Paeng_Tsinelas_Equip        (1..24)  : Grabs Spartan tsinelas in right hand, cocky slap against left palm, pivots into guard
    5. AN_C06_Paeng_Tsinelas_HoldLoop     (1..48)  : Seamless classic Tumbang Preso ~35-deg right side-arm aim sighting downrange
    6. AN_C06_Paeng_Tsinelas_Throw        (1..30)  : Explosive side-arm slipper whip (release f12), hard foot pivot, big follow-through & bounce
  Skill 3 — Bahay-Bahayan (Cardboard Street Fort Wall):
    7. AN_C06_Paeng_Bahay_Equip           (1..24)  : Lifts both open palms wide at chest framing cardboard wall, playful architect squat
    8. AN_C06_Paeng_Bahay_HoldLoop        (1..48)  : Seamless wide open-palm cardboard framing stance shifting weight eagerly side-to-side
    9. AN_C06_Paeng_Bahay_BuildCast       (1..34)  : Low anticipation dip -> explosive DOUBLE-PALM SHOVE upright -> proud right-foot stomp brace

  Shared Target Clip (proportion-adaptive across ALL 12 canonical Youngstars, skirt & pouch_swing safe!):
   10. AN_C06_Paeng_Target_TumbangPreso_Knockback (1..36) : Violent backward chest jolt, windmilling stumble onto heels, wide braking skid & shake-off

Exporter & Reusable Engine API:
  Exposes `get_paeng_action_evaluators()`, `get_shared_target_evaluators()`, `bake_canonical_action`,
  `solve_limb_ik` (`solve_2bone_ik_auto`), `aim_bone_world` (`aim_bone_world_y`), `ground_feet_flat`,
  `zero_scale_fcurves` (`strip_scale_fcurves`), `apply_kid_pose`, `PAENG_CLIPS`, `TARGET_CLIPS`,
  and `eval_target_tumbang_preso_knockback` so Unity exporters can import and bake natively onto ALL 12 Youngstars.

Blender 5.3 APIs used:
  - action.layers / strip.channelbags (slotted actions in Blender 5.x)
  - scene.render.engine = 'BLENDER_EEVEE'
  - bpy.data.meshes / bmesh / mathutils / bpy.data.images (numpy pixel compositing)
"""

import math
import os
import tempfile
import bpy
import bmesh
import numpy as np
from mathutils import Vector, Euler, Quaternion, Matrix

MM = 0.001
FPS = 30

CHARS_ROOT   = "/Users/virgiliosalcedo/Desktop/KALYEAH-PREP/final characters"
PAENG_BLEND  = os.path.join(CHARS_ROOT, "C06_Paeng",  "C06_Paeng.blend")
ORIANG_BLEND = os.path.join(CHARS_ROOT, "C05_Oriang", "C05_Oriang.blend")
INGGO_BLEND  = os.path.join(CHARS_ROOT, "C03_Inggo",  "C03_Inggo.blend")
JOPAY_BLEND  = os.path.join(CHARS_ROOT, "C04_Jopay",  "C04_Jopay.blend")
KIKAY_BLEND  = os.path.join(CHARS_ROOT, "C07_Kikay",  "C07_Kikay.blend")
OUT_BLEND    = os.path.join(CHARS_ROOT, "C06_Paeng",  "C06_Paeng_AllSkills_Animations.blend")
QA_LOCAL_PNG = os.path.join(CHARS_ROOT, "C06_Paeng",  "paeng_animations_qa.png")

WITNESS_STAGE_X = 2.40   # Witness skirted target C05_Oriang X position in showcase stage

# Reference rig proportions (C03_Inggo) for proportion-adaptive shared target clip across all 12 kids
REF_PEL_Z     = 0.4666
REF_SH_Z      = 0.6735
REF_FT_Z      = 0.0566
REF_USABLE_LG = REF_PEL_Z - REF_FT_Z   # 0.4100 m
REF_ARM_LEN   = 0.2463

# Calibrated Paeng prop dimensions (1 Blender unit = 1 metre)
PALM_GRIP_OFFSET   = 0.038
MATCHBOX_L         = 58.0 * MM
MATCHBOX_W         = 40.0 * MM
MATCHBOX_H         = 18.0 * MM
TINGTING_LEN       = 255.0 * MM
TINGTING_RAD       = 2.6 * MM
SLIPPER_LEN        = 190.0 * MM
SLIPPER_W          = 78.0 * MM
SLIPPER_THICK      = 15.0 * MM
CARDBOARD_W        = 760.0 * MM
CARDBOARD_H        = 820.0 * MM
CARDBOARD_THICK    = 14.0 * MM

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
# Reused directly from build_oriang_animations.py + pouch_swing secondary motion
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


def orient_hand_zero_twist(arm, pb_forearm, pb_hand, aim_w, palm_dir_w=None, side='l', max_twist_deg=58.0):
    """Zero-twist anatomical hand orientation with forearm twist sharing (strictly <= 58 deg wrist twist)."""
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
    if grip_style == 'pinch':
        # Sliding matchbox tray / delicate tingting grip
        per_finger = [0.36, 0.44, 0.72, 0.78]
        splay_mult = 0.24
    elif grip_style == 'cup':
        # Protective cupped hand cradling matchbox + spider
        per_finger = [0.46, 0.52, 0.54, 0.50]
        splay_mult = 0.34
    elif grip_style == 'point':
        # Cheeky index tap on matchbox / Tumbang Preso downrange sighting finger!
        per_finger = [0.05, 0.78, 0.86, 0.90]
        splay_mult = 0.14
    elif grip_style == 'flat_palm':
        # Open flat palm for cardboard fort wall framing / double-palm shove / matchbox tray
        per_finger = [0.05, 0.06, 0.07, 0.09]
        splay_mult = 0.42
    elif grip_style == 'slipper_grip':
        # Firm athletic pinch-wrap gripping Spartan tsinelas slipper edge
        per_finger = [0.64, 0.78, 0.84, 0.80]
        splay_mult = 0.18
    elif grip_style == 'grace':
        per_finger = [0.12, 0.18, 0.26, 0.20]
        splay_mult = 0.58
    elif grip_style == 'bar':
        per_finger = [0.88, 0.94, 0.94, 0.88]
        splay_mult = 0.08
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

    if grip_style == 'pinch':
        thumb_spec = [("01", sign * 30.0, -sign * 22.0), ("02", sign * 24.0, 0.0), ("03", sign * 16.0, 0.0)]
    elif grip_style == 'cup':
        thumb_spec = [("01", sign * 24.0, -sign * 24.0), ("02", sign * 24.0, 0.0), ("03", sign * 16.0, 0.0)]
    elif grip_style == 'point':
        thumb_spec = [("01", sign * 34.0, -sign * 18.0), ("02", sign * 30.0, 0.0), ("03", sign * 20.0, 0.0)]
    elif grip_style == 'flat_palm':
        thumb_spec = [("01", sign * 8.0, -sign * 18.0), ("02", sign * 6.0, 0.0), ("03", sign * 4.0, 0.0)]
    elif grip_style == 'slipper_grip':
        thumb_spec = [("01", sign * 38.0, -sign * 28.0), ("02", sign * 34.0, 0.0), ("03", sign * 24.0, 0.0)]
    elif grip_style == 'bar':
        thumb_spec = [("01", sign * 42.0, -sign * 28.0), ("02", sign * 48.0, 0.0), ("03", sign * 38.0, 0.0)]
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
    pouch_out_deg=3.0, pouch_back_deg=0.0,
    skirt_billow=4.5, skirt_swish_yaw=0.0,
    skirt_wave_phase=0.0, skirt_wave_amp=0.0,
    skirt_wind_xy=(0.0, 0.0),
):
    """
    Secondary motion for canonical `pouch_swing` (present on ALL 12 Youngstars!)
    plus leg-clearance-safe layered skirt & bag drape on skirted girls (Oriang, Kikay, Narda).
    """
    # 1. Canonical waist ammo pouch (`pouch_swing` on front-right hip, X < 0, Y < 0)
    pb_pouch = arm.pose.bones.get("pouch_swing")
    if pb_pouch is not None:
        # Counter pelvis pitch gently so pouch hangs naturally with gravity + lap clearance in deep squats!
        grav_x = clamp(pelvis_pitch * 0.55 + pouch_back_deg, -55.0, 22.0)
        # Positive rotation around +Y swings a downward-hanging right-hip pouch OUTWARD (-X) away from thigh!
        out_y  = clamp(-pelvis_roll * 0.40 + pouch_out_deg, -12.0, 32.0)
        q_pouch = Quaternion(Vector((0.0, 1.0, 0.0)), deg(out_y)) @ Quaternion(Vector((1.0, 0.0, 0.0)), deg(grav_x))
        apply_bone_world_delta_rot(arm, pb_pouch, q_pouch)

    # 2. Optional hip bag (Oriang)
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

    # 3. Skirted girls (C05_Oriang 3-seg, C07_Kikay 2-seg, C01_Narda) — capsule-clearance safe!
    pb_root = arm.pose.bones.get("skirt_root")
    if pb_root is None:
        return

    q_grav = Quaternion(Vector((1.0, 0.0, 0.0)), deg(clamp(pelvis_pitch * 0.85, -18.0, 18.0))) @ \
             Quaternion(Vector((0.0, 1.0, 0.0)), deg(clamp(-pelvis_roll * 0.45, -12.0, 12.0)))
    apply_bone_world_delta_rot(arm, pb_root, q_grav)
    bpy.context.view_layer.update()

    pel_w = arm.matrix_world @ arm.pose.bones["pelvis"].head
    pel_rest_z = arm.data.bones["pelvis"].head_local.z
    crouch_drop = max(0.0, pel_rest_z - pel_w.z)
    crouch_front_extra = clamp(crouch_drop * 115.0, 0.0, 14.0)

    thigh_spheres = []
    for side in ('l', 'r'):
        pb_th = arm.pose.bones.get(f"thigh_{side}")
        pb_cf = arm.pose.bones.get(f"calf_{side}")
        if pb_th and pb_cf:
            p_th = arm.matrix_world @ pb_th.head
            p_cf = arm.matrix_world @ pb_cf.head
            for frac, rad_p in ((0.28, 0.072), (0.55, 0.078), (0.80, 0.078), (0.98, 0.074)):
                thigh_spheres.append((lerp_vec(p_th, p_cf, frac), rad_p))

    yaw_q = Quaternion(Vector((0.0, 0.0, 1.0)), deg(pelvis_yaw))
    up_z = Vector((0.0, 0.0, 1.0))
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
        pb3 = arm.pose.bones.get(f"skirt_{cname}_03") or arm.pose.bones.get(f"skirt_{cname}_02") or pb1
        if pb1 is None or pb3 is None:
            chain_flares.append(clamp(skirt_billow + ripple, 2.0, 52.0))
            chain_push_dirs.append(rad_w.copy())
            continue
        p1_head = arm.matrix_world @ pb1.head
        p3_nat = arm.matrix_world @ pb3.tail
        nat_v = p3_nat - p1_head

        push_dir = rad_w.copy()
        if cname == "fl":
            fwd_bias_dir = (yaw_q @ Vector((0.30, -0.954, 0.0))).normalized()
        elif cname == "fr":
            fwd_bias_dir = (yaw_q @ Vector((-0.30, -0.954, 0.0))).normalized()
        else:
            fwd_bias_dir = rad_w

        nat_rad = max(0.0, nat_v.x * fwd_bias_dir.x + nat_v.y * fwd_bias_dir.y)
        nat_dz  = max(0.06, -nat_v.z)
        nat_ang = math.degrees(math.atan2(nat_rad, nat_dz))

        leg_extra = 0.0
        for sp_c, sp_r in thigh_spheres:
            rel = sp_c - p1_head
            dz = -rel.z
            if dz < 0.03 or dz > 0.30:
                continue
            along = rel.x * fwd_bias_dir.x + rel.y * fwd_bias_dir.y
            perp_v = Vector((rel.x - along * fwd_bias_dir.x, rel.y - along * fwd_bias_dir.y, 0.0))
            perp_d = perp_v.length
            if perp_d < sp_r + 0.095:
                sector_w = clamp(1.0 - max(0.0, perp_d - sp_r * 0.55) / 0.115, 0.0, 1.0)
                req_rad = along + sp_r * (1.06 + 0.08 * sector_w)
                if req_rad > 0.0:
                    req_ang = math.degrees(math.atan2(req_rad, dz))
                    need = max(0.0, (req_ang - nat_ang) * sector_w)
                    leg_extra = max(leg_extra, need)

        if leg_extra > 1.0 and cname in ("fl", "fr"):
            blend_w = clamp(leg_extra / 16.0, 0.0, 0.88)
            push_dir = lerp_vec(rad_w, fwd_bias_dir, blend_w).normalized()

        front_bias = crouch_front_extra if cname in ("f", "fl", "fr") else (crouch_front_extra * 0.35)
        total_flare = clamp(skirt_billow + ripple + max(leg_extra, front_bias), 2.0, 52.0)
        chain_flares.append(total_flare)
        chain_push_dirs.append(push_dir)

    smooth_flares = []
    for i in range(8):
        f_prev = chain_flares[(i - 1) % 8]
        f_curr = chain_flares[i]
        f_next = chain_flares[(i + 1) % 8]
        blended = 0.22 * f_prev + 0.56 * f_curr + 0.22 * f_next
        smooth_flares.append(max(blended, f_curr * 0.96))

    for idx, (cname, rad_rest) in enumerate(SKIRT_CHAINS):
        flare_dir = chain_push_dirs[idx]
        flare_ax = flare_dir.cross(up_z).normalized()
        flare_tot = smooth_flares[idx]
        theta = idx * (2.0 * math.pi / 8.0)
        hem_ripple = skirt_wave_amp * 0.65 * math.sin(skirt_wave_phase + theta - 0.9)

        has_03 = arm.pose.bones.get(f"skirt_{cname}_03") is not None
        if has_03:
            seg_specs = [
                ("01", flare_tot * 0.72, skirt_swish_yaw * 0.25, wind_mag * 0.30),
                ("02", flare_tot * 0.18 + hem_ripple * 0.40, skirt_swish_yaw * 0.40, wind_mag * 0.40),
                ("03", flare_tot * 0.10 + hem_ripple * 0.60, skirt_swish_yaw * 0.35, wind_mag * 0.30),
            ]
        else:
            seg_specs = [
                ("01", flare_tot * 0.75, skirt_swish_yaw * 0.40, wind_mag * 0.45),
                ("02", flare_tot * 0.25 + hem_ripple * 0.65, skirt_swish_yaw * 0.60, wind_mag * 0.55),
            ]
        for seg, f_deg, sw_deg, w_deg in seg_specs:
            pb = arm.pose.bones.get(f"skirt_{cname}_{seg}")
            if pb is None:
                continue
            q_fl = Quaternion(flare_ax, deg(clamp(f_deg, -4.0, 36.0)))
            q_sw = Quaternion(up_z,     deg(clamp(sw_deg, -14.0, 14.0)))
            q_wd = Quaternion(wind_ax,  deg(clamp(w_deg, -10.0, 10.0))) if wind_mag > 1e-4 else Quaternion((1, 0, 0, 0))
            apply_bone_world_delta_rot(arm, pb, q_sw @ q_wd @ q_fl)
            bpy.context.view_layer.update()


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
    foot_l_xy=( 0.125, -0.055), foot_r_xy=(-0.125,  0.055),
    foot_l_z=0.0, foot_r_z=0.0,
    foot_l_pitch=0.0, foot_r_pitch=0.0,
    foot_l_yaw=0.0, foot_r_yaw=0.0,
    ball_l_flat=False, ball_r_flat=False,
    knee_l_bias=Vector(( 0.15, -0.38, -0.10)),
    knee_r_bias=Vector((-0.15, -0.38, -0.10)),
    hand_l_tgt=Vector(( 0.22, -0.12, 0.54)),
    hand_r_tgt=Vector((-0.22, -0.12, 0.54)),
    elbow_l_off=Vector(( 0.22,  0.20, -0.14)),
    elbow_r_off=Vector((-0.22,  0.20, -0.14)),
    hand_aim_l=Vector(( 0.14, -0.70, -0.68)),
    hand_aim_r=Vector((-0.14, -0.70, -0.68)),
    palm_l=None, palm_r=None,
    hand_curl_l=0.35, hand_curl_r=0.35,
    hand_spread_l=0.30, hand_spread_r=0.30,
    grip_l='default', grip_r='default',
    blink_l=0.0, blink_r=0.0,
    pouch_out_deg=3.0, pouch_back_deg=0.0,
    skirt_billow=4.5, skirt_swish_yaw=0.0,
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

    # Secondary waist pouch + skirted-girl drape (active automatically where bones exist!)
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
# BASE READY STANCES (Paeng Scrappy Rascal Ready & Shared Target Ready)
# C06_Paeng measured proportions: pelZ=0.4657, footZ=0.0565, shZ=0.7073, armL=0.2702
# ---------------------------------------------------------------------------
def eval_paeng_ready(u=0.0):
    """Scrappy, bouncy neighborhood street-game champion ready stance."""
    w = u * 2.0 * math.pi
    b = math.sin(w)
    return dict(
        pelvis_dx=0.0, pelvis_dy=0.0, pelvis_dz=-0.030 + 0.008 * b,
        pelvis_pitch=-5.0, pelvis_roll=1.5, pelvis_yaw=5.0,
        spine_pitch=-4.0, spine_roll=-1.5, spine_yaw=-5.0,
        head_pitch=8.0, head_roll=-3.5, head_yaw=2.0,
        clav_lift_l=5.0, clav_lift_r=5.0,
        clav_fwd_l=3.0, clav_fwd_r=3.0,
        foot_l_xy=( 0.128, -0.060), foot_r_xy=(-0.128,  0.055),
        foot_l_z=0.0, foot_r_z=0.0,
        foot_l_pitch=0.0, foot_r_pitch=0.0,
        foot_l_yaw=10.0, foot_r_yaw=-14.0,
        ball_l_flat=False, ball_r_flat=False,
        knee_l_bias=Vector(( 0.16, -0.38, -0.10)),
        knee_r_bias=Vector((-0.16, -0.38, -0.10)),
        hand_l_tgt=Vector(( 0.225, -0.120, 0.535 + 0.008 * b)),
        hand_r_tgt=Vector((-0.225, -0.110, 0.535 + 0.008 * b)),
        elbow_l_off=Vector(( 0.23,  0.20, -0.14)),
        elbow_r_off=Vector((-0.23,  0.20, -0.14)),
        hand_aim_l=Vector(( 0.14, -0.70, -0.68)),
        hand_aim_r=Vector((-0.14, -0.70, -0.68)),
        palm_l=Vector((-0.88, -0.22, -0.18)),
        palm_r=Vector(( 0.88, -0.22, -0.18)),
        hand_curl_l=0.40, hand_curl_r=0.40,
        hand_spread_l=0.28, hand_spread_r=0.28,
        grip_l='default', grip_r='default',
        pouch_out_deg=3.0, pouch_back_deg=1.0,
    )


def eval_shared_ready(u=0.0):
    w = u * 2.0 * math.pi
    b = math.sin(w)
    return dict(
        proportional=True,
        pelvis_dx=0.0, pelvis_dy=0.0, pelvis_dz=-0.028 + 0.008 * b,
        pelvis_pitch=-6.0, pelvis_roll=0.0, pelvis_yaw=6.0,
        spine_pitch=-4.0, spine_roll=0.0, spine_yaw=-6.0,
        head_pitch=8.0, head_roll=-2.0, head_yaw=2.0,
        clav_lift_l=4.0, clav_lift_r=4.0,
        foot_l_xy=( 0.125, -0.065), foot_r_xy=(-0.125,  0.055),
        foot_l_z=0.0, foot_r_z=0.0,
        foot_l_pitch=0.0, foot_r_pitch=0.0,
        foot_l_yaw=8.0, foot_r_yaw=-12.0,
        ball_l_flat=False, ball_r_flat=False,
        knee_l_bias=Vector(( 0.15, -0.38, -0.10)),
        knee_r_bias=Vector((-0.15, -0.38, -0.10)),
        hand_l_tgt=Vector(( 0.215, -0.120, 0.500 + 0.008 * b)),
        hand_r_tgt=Vector((-0.215, -0.105, 0.500 + 0.008 * b)),
        elbow_l_off=Vector(( 0.21,  0.22, -0.14)),
        elbow_r_off=Vector((-0.21,  0.22, -0.14)),
        hand_aim_l=Vector(( 0.10, -0.65, -0.75)),
        hand_aim_r=Vector((-0.10, -0.65, -0.75)),
        palm_l=Vector((-0.85, -0.25, -0.20)),
        palm_r=Vector(( 0.85, -0.25, -0.20)),
        hand_curl_l=0.42, hand_curl_r=0.42,
        pouch_out_deg=3.0, pouch_back_deg=1.0,
        skirt_billow=5.0, skirt_swish_yaw=0.0,
        skirt_wave_phase=w, skirt_wave_amp=1.5,
    )


# ===========================================================================
# SKILL 1 — GAGAMBA (Equip 24f, HoldLoop 48f, Place 32f)
# Sneaky neighborhood fighting-spider rascal with matchbox + tingting stick!
# ===========================================================================
def eval_gagamba_hold_loop(u):
    """
    2. AN_C06_Paeng_Gagamba_HoldLoop (1..48, seamless 0.000000m loop!):
    Sneaky rascal crouch-ready stance holding the matchbox + tingting stick gently in front of chest
    with both hands cupped protectively around it; playful shoulder bounce & quick glances left/right!
    (QA PANEL 1 at f12 -> u = 11/47 ~ 0.234!)
    """
    w  = u * 2.0 * math.pi
    s1 = math.sin(w)
    c1 = math.cos(w)
    s2 = math.sin(2.0 * w)
    c2 = math.cos(2.0 * w)

    # Quick cheeky glances left & right looking for a sneaky trap spot + light tingting coax taps!
    glance_yaw  = 24.0 * s1 + 5.0 * s2
    glance_roll = -7.5 * s1
    bounce      = 0.5 - 0.5 * c2
    ting_tap    = (max(0.0, math.sin(3.0 * w)) ** 5)  # authentic Filipino kid light tingting-stick coax tap!

    return dict(
        pelvis_dx=0.014 * s1,
        pelvis_dy=0.006 * c1,
        pelvis_dz=-0.088 + 0.015 * c2,
        pelvis_pitch=-11.0 - 2.0 * bounce,
        pelvis_roll=-3.0 * s1,
        pelvis_yaw=5.5 * s1,
        spine_pitch=-12.0 - 2.5 * bounce,
        spine_roll=-3.5 * s1,
        spine_yaw=9.5 * s1,
        head_pitch=14.0 - 2.5 * bounce,       # mischievous bright eyes scanning ahead from crouch!
        head_roll=glance_roll,
        head_yaw=glance_yaw,
        clav_lift_l=10.0 + 4.5 * bounce,      # sneaky hunched shoulders bouncing!
        clav_lift_r=11.0 + 4.5 * bounce,
        clav_fwd_l=18.0 + 3.0 * bounce,
        clav_fwd_r=18.0 + 3.0 * bounce,
        foot_l_xy=( 0.145, -0.078),
        foot_r_xy=(-0.145,  0.072),
        foot_l_z=0.0, foot_r_z=0.0,
        foot_l_pitch=0.0, foot_r_pitch=0.0,
        foot_l_yaw=14.0, foot_r_yaw=-16.0,
        ball_l_flat=False, ball_r_flat=False,
        knee_l_bias=Vector(( 0.20, -0.40, -0.04)),
        knee_r_bias=Vector((-0.20, -0.40, -0.04)),
        # Left palm cradling matchbox out front of chest (clean spacing & wide elbows for TPS silhouette!)
        hand_l_tgt=Vector(( 0.098 + 0.012 * s1, -0.268 - 0.010 * c1, 0.515 + 0.016 * c2)),
        elbow_l_off=Vector(( 0.28,  0.06, -0.10)),
        hand_aim_l=Vector((-0.30, -0.91,  0.26)),
        palm_l=Vector((-0.24, -0.14,  0.96)),     # cupped upward palm cradling matchbox!
        hand_curl_l=0.38, hand_spread_l=0.32, grip_l='cup',
        # Right hand hovering protectively beside/above matchbox gently tapping tingting stick!
        hand_r_tgt=Vector((-0.096 + 0.012 * s1, -0.262 - 0.010 * c1, 0.546 + 0.016 * c2 + 0.014 * ting_tap)),
        elbow_r_off=Vector((-0.28,  0.06, -0.08)),
        hand_aim_r=Vector(( 0.30, -0.91,  0.22 + 0.14 * ting_tap)),
        palm_r=Vector(( 0.55, -0.22, -0.80)),     # protective shelter palm angled inward-down over matchbox!
        hand_curl_r=0.40 - 0.08 * ting_tap, hand_spread_r=0.28, grip_r='pinch',
        blink_l=0.0, blink_r=0.0,
        pouch_out_deg=9.0 + 2.0 * bounce, pouch_back_deg=4.0 + 2.5 * c2,
    )


def eval_gagamba_equip(u):
    """
    1. AN_C06_Paeng_Gagamba_Equip (1..24, non-loop):
      f1..f9   : Reaches to left hip pocket grabbing matchbox + tingting
      f10..f19 : Brings matchbox out in left palm & slides tray slightly with right fingers
      f20..f24 : Leans head curiously forward admiring his fighting spider -> into Gagamba_HoldLoop!
    """
    ready = eval_paeng_ready(0.0)
    hold0 = eval_gagamba_hold_loop(0.0)

    pocket = dict(
        pelvis_dx=0.016, pelvis_dy=0.008, pelvis_dz=-0.056,
        pelvis_pitch=-9.0, pelvis_roll=-5.0, pelvis_yaw=14.0,
        spine_pitch=-8.0, spine_roll=-5.0, spine_yaw=16.0,
        head_pitch=-8.0, head_roll=-8.0, head_yaw=18.0,
        clav_lift_l=2.0, clav_lift_r=8.0, clav_fwd_l=4.0, clav_fwd_r=8.0,
        foot_l_xy=( 0.135, -0.065), foot_r_xy=(-0.135,  0.060),
        foot_l_z=0.0, foot_r_z=0.0,
        foot_l_pitch=0.0, foot_r_pitch=0.0,
        foot_l_yaw=12.0, foot_r_yaw=-15.0,
        ball_l_flat=False, ball_r_flat=False,
        knee_l_bias=Vector(( 0.17, -0.39, -0.08)),
        knee_r_bias=Vector((-0.17, -0.39, -0.08)),
        # Left hand dips cleanly to left shorts pocket!
        hand_l_tgt=Vector(( 0.195, -0.070, 0.455)),
        elbow_l_off=Vector(( 0.26,  0.18, -0.04)),
        hand_aim_l=Vector((-0.18, -0.52, -0.83)),
        palm_l=Vector((-0.88, -0.25, -0.40)),
        hand_curl_l=0.58, hand_spread_l=0.20, grip_l='pinch',
        # Right hand poised eagerly ready to slide the tray open!
        hand_r_tgt=Vector((-0.195, -0.175, 0.560)),
        elbow_r_off=Vector((-0.26,  0.14, -0.10)),
        hand_aim_r=Vector(( 0.30, -0.88, -0.36)),
        palm_r=Vector(( 0.85, -0.25,  0.46)),
        hand_curl_r=0.34, hand_spread_r=0.32, grip_r='pinch',
        pouch_out_deg=7.0, pouch_back_deg=4.0,
    )

    present_start = dict(
        pelvis_dx=0.0, pelvis_dy=-0.008, pelvis_dz=-0.068,
        pelvis_pitch=-10.0, pelvis_roll=2.0, pelvis_yaw=-4.0,
        spine_pitch=-12.0, spine_roll=2.0, spine_yaw=-4.0,
        head_pitch=-12.0, head_roll=-6.0, head_yaw=4.0,
        clav_lift_l=10.0, clav_lift_r=12.0, clav_fwd_l=18.0, clav_fwd_r=18.0,
        foot_l_xy=( 0.142, -0.075), foot_r_xy=(-0.142,  0.068),
        foot_l_z=0.0, foot_r_z=0.0,
        foot_l_pitch=0.0, foot_r_pitch=0.0,
        foot_l_yaw=14.0, foot_r_yaw=-16.0,
        ball_l_flat=False, ball_r_flat=False,
        knee_l_bias=Vector(( 0.19, -0.40, -0.06)),
        knee_r_bias=Vector((-0.19, -0.40, -0.06)),
        hand_l_tgt=Vector(( 0.088, -0.250, 0.575)),
        elbow_l_off=Vector(( 0.27,  0.07, -0.10)),
        hand_aim_l=Vector((-0.24, -0.92,  0.28)),
        palm_l=Vector((-0.22, -0.14,  0.96)),
        hand_curl_l=0.14, hand_spread_l=0.35, grip_l='flat_palm',
        hand_r_tgt=Vector((-0.048, -0.256, 0.592)),
        elbow_r_off=Vector((-0.27,  0.06, -0.08)),
        hand_aim_r=Vector(( 0.36, -0.90,  0.20)),
        palm_r=Vector(( 0.50, -0.25, -0.82)),
        hand_curl_r=0.45, hand_spread_r=0.22, grip_r='pinch',
        pouch_out_deg=6.0, pouch_back_deg=2.0,
    )

    admire = dict(present_start)
    admire["pelvis_dy"] = -0.015
    admire["pelvis_dz"] = -0.082
    admire["spine_pitch"] = -18.0
    admire["head_pitch"] = -16.0            # leans head curiously forward admiring his prize spider!
    admire["head_roll"] = -11.0
    admire["head_yaw"] = -5.0
    admire["hand_r_tgt"] = Vector((-0.108, -0.250, 0.602))  # crisp matchbox tray slide-open pull!
    admire["hand_aim_r"] = Vector(( 0.18, -0.92,  0.34))
    admire["pouch_out_deg"] = 8.0

    if u < 0.35:
        return blend_pose_dicts(ready, pocket, smoothstep(u / 0.35))
    elif u < 0.54:
        return blend_pose_dicts(pocket, present_start, ease_out_cubic((u - 0.35) / 0.19))
    elif u < 0.78:
        return blend_pose_dicts(present_start, admire, smoothstep((u - 0.54) / 0.24))
    else:
        return blend_pose_dicts(admire, hold0, smoothstep((u - 0.78) / 0.22))


def eval_gagamba_place(u):
    """
    3. AN_C06_Paeng_Gagamba_Place (1..32, non-loop):
      f1..f14  : Drops smoothly into an authentic low Filipino street-kid squat (wide V-knees, zero clipping!)
      f14..f20 : Carefully sets matchbox + tingting stick flat onto street right in front of feet (hands ~Z=0.08-0.11m!)
      f20..f24 : Quick cheeky tap on matchbox lid with right index finger!
      f25..f32 : Springs energetically upright into ready stance!
    (QA PANEL 2 at f16 -> u = 15/31 ~ 0.484!)
    """
    hold0 = eval_gagamba_hold_loop(0.0)
    ready = eval_paeng_ready(0.0)

    # Authentic deep Filipino street-kid tingkayad squat (pelvis_dz = -0.252 -> pelZ=0.214m, knees wide open!)
    # Torso leans forward cleanly so wrists reach Z ~ 0.08m effortlessly right in front of wide-open knees!
    squat_place = dict(
        pelvis_dx=0.0, pelvis_dy=-0.022, pelvis_dz=-0.252,
        pelvis_pitch=-24.0, pelvis_roll=0.0, pelvis_yaw=0.0,
        spine_pitch=-34.0, spine_roll=-2.0, spine_yaw=2.0,
        head_pitch=8.0, head_roll=-7.0, head_yaw=3.0,    # peering intently down at his spider trap!
        clav_lift_l=-12.0, clav_lift_r=-12.0,
        clav_fwd_l=24.0, clav_fwd_r=24.0,
        foot_l_xy=( 0.165, -0.020), foot_r_xy=(-0.165,  0.020),
        foot_l_z=0.0, foot_r_z=0.0,
        foot_l_pitch=0.0, foot_r_pitch=0.0,
        foot_l_yaw=24.0, foot_r_yaw=-24.0,
        ball_l_flat=False, ball_r_flat=False,
        # Knees flared WIDE outward so BOTH arms pass cleanly in front with zero knee/thigh clipping!
        knee_l_bias=Vector(( 0.36, -0.38,  0.08)),
        knee_r_bias=Vector((-0.36, -0.38,  0.08)),
        # Hands cleanly in front of feet at Z ~ 0.08m setting matchbox + tingting flat onto the street!
        hand_l_tgt=Vector(( 0.062, -0.272, 0.074)),
        elbow_l_off=Vector(( 0.22, -0.04,  0.14)),
        hand_aim_l=Vector((-0.24, -0.84, -0.48)),
        palm_l=Vector((-0.78, -0.24, -0.58)),
        hand_curl_l=0.34, hand_spread_l=0.28, grip_l='cup',
        hand_r_tgt=Vector((-0.064, -0.268, 0.082)),
        elbow_r_off=Vector((-0.22, -0.04,  0.14)),
        hand_aim_r=Vector(( 0.24, -0.84, -0.48)),
        palm_r=Vector(( 0.78, -0.24, -0.58)),
        hand_curl_r=0.36, hand_spread_r=0.25, grip_r='pinch',
        blink_l=0.0, blink_r=0.0,
        # Swing hip pouch FORWARD & UP over lap clear of right thigh in deep squat!
        pouch_out_deg=18.0, pouch_back_deg=-42.0,
    )

    tap_lift = dict(squat_place)
    tap_lift["pelvis_dz"] = -0.225
    tap_lift["spine_pitch"] = -24.0
    tap_lift["head_pitch"] = 2.0
    tap_lift["head_roll"] = 8.0
    tap_lift["hand_l_tgt"] = Vector(( 0.135, -0.245, 0.195))
    tap_lift["hand_aim_l"] = Vector(( 0.10, -0.82, -0.56))
    tap_lift["hand_r_tgt"] = Vector((-0.052, -0.278, 0.195))   # cocked up for cheeky index tap!
    tap_lift["hand_aim_r"] = Vector(( 0.22, -0.78, -0.58))
    tap_lift["palm_r"]     = Vector(( 0.25, -0.25, -0.94))
    tap_lift["grip_r"]     = 'point'

    tap_down = dict(tap_lift)
    tap_down["hand_r_tgt"] = Vector((-0.042, -0.282, 0.120))   # crisp cheeky tap on matchbox lid!
    tap_down["head_roll"]  = 11.0
    tap_down["blink_r"]    = 0.55                              # cheeky rascal wink!

    if u < 0.42:
        # Smooth drop into deep squat (f1..f14)
        s = smoothstep(u / 0.42)
        res = blend_pose_dicts(hold0, squat_place, s)
        # Keep hands leading forward smoothly outside knees as he drops!
        arc = math.sin(s * math.pi)
        res["hand_l_tgt"] = res["hand_l_tgt"] + Vector(( 0.030 * arc, -0.040 * arc, 0.0))
        res["hand_r_tgt"] = res["hand_r_tgt"] + Vector((-0.030 * arc, -0.040 * arc, 0.0))
        return res
    elif u < 0.60:
        # Careful steady placement flat onto the street (f14..f20, Panel 2 at f16!)
        s = (u - 0.42) / 0.18
        res = dict(squat_place)
        # Tiny careful settling touch down onto the street
        settle = math.sin(s * math.pi)
        res["pelvis_dz"] = -0.242 - 0.006 * settle
        res["hand_l_tgt"] = squat_place["hand_l_tgt"] + Vector((0.0, -0.006 * settle, -0.006 * settle))
        res["hand_r_tgt"] = squat_place["hand_r_tgt"] + Vector((0.0, -0.006 * settle, -0.006 * settle))
        return res
    elif u < 0.68:
        # Lift right index finger for cheeky tap (f20..f22)
        return blend_pose_dicts(squat_place, tap_lift, ease_out_cubic((u - 0.60) / 0.08))
    elif u < 0.74:
        # Quick cheeky tap down (f22..f24)!
        return blend_pose_dicts(tap_lift, tap_down, ease_in_cubic((u - 0.68) / 0.06))
    else:
        # Energetic spring upright into scrappy ready stance (f25..f32)!
        s = (u - 0.74) / 0.26
        res = blend_pose_dicts(tap_down, ready, ease_out_cubic(s))
        # Lively knee rebound overshoot (keeps soles grounded flat at Z=0.000m!)
        res["pelvis_dz"] = min(-0.022, res["pelvis_dz"] + 0.024 * math.sin(s * math.pi))
        return res


# ===========================================================================
# SKILL 2 — TSINELAS (Equip 24f, HoldLoop 48f, Throw 30f)
# Classic Filipino Tumbang Preso side-arm Spartan slipper aim & explosive whip!
# ===========================================================================
def eval_tsinelas_hold_loop(u):
    """
    5. AN_C06_Paeng_Tsinelas_HoldLoop (1..48, seamless 0.000000m loop!):
    Classic Tumbang Preso side-arm aim! Body angled ~35 deg right, right arm cocked back/wide
    holding the Spartan slipper ready to whip, left arm extended pointing downrange sighting
    the milk can, athletic knees bobbing eagerly!
    (QA PANEL 3 at f12 -> u = 11/47 ~ 0.234!)
    """
    w  = u * 2.0 * math.pi
    s1 = math.sin(w)
    c1 = math.cos(w)
    s2 = math.sin(2.0 * w)
    c2 = math.cos(2.0 * w)
    bob = 0.5 - 0.5 * c2

    return dict(
        pelvis_dx=-0.014 + 0.010 * s1,
        pelvis_dy=0.012 + 0.008 * c1,
        pelvis_dz=-0.084 + 0.014 * c2,          # Authentic low Tumbang Preso flat-spin aim crouch!
        pelvis_pitch=-11.5 - 2.0 * bob,
        pelvis_roll=4.5 + 2.0 * s1,
        pelvis_yaw=-25.0 + 3.0 * s1,            # Hips coiled right for side-arm frisbee whip!
        spine_pitch=-8.0 - 1.5 * bob,
        spine_roll=5.0 + 2.0 * s1,
        spine_yaw=-16.0 + 3.0 * s1,             # Total ~41 deg athletic side-on Tumbang Preso angle!
        head_pitch=13.0 + 1.5 * bob,
        head_roll=-5.5 + 2.0 * s1,
        head_yaw=40.0 - 5.0 * s1,               # Eyes locked dead-straight downrange (-Y) onto milk lata can!
        clav_lift_l=9.0 + 2.5 * bob,
        clav_lift_r=8.0 + 3.0 * bob,
        clav_fwd_l=18.0,
        clav_fwd_r=-12.0 - 2.5 * s1,
        # Athletic side-on Tumbang Preso stance (left foot front behind toe-line, right foot anchored back-right!)
        foot_l_xy=( 0.136, -0.122),
        foot_r_xy=(-0.158,  0.110),
        foot_l_z=0.0, foot_r_z=0.0,
        foot_l_pitch=0.0, foot_r_pitch=0.0,
        foot_l_yaw=10.0, foot_r_yaw=-42.0,
        ball_l_flat=False, ball_r_flat=False,
        knee_l_bias=Vector(( 0.14, -0.43, -0.05)),
        knee_r_bias=Vector((-0.25, -0.34, -0.05)),
        # Left arm extended pointing cleanly downrange (-Y) sighting the milk can inside chalk circle!
        hand_l_tgt=Vector(( 0.138 + 0.008 * c1, -0.312 - 0.010 * s2, 0.642 + 0.014 * c2)),
        elbow_l_off=Vector(( 0.24,  0.04, -0.14)),
        hand_aim_l=Vector(( 0.04, -0.98,  0.10)),
        palm_l=Vector((-0.94, -0.10, -0.30)),
        hand_curl_l=0.40, hand_spread_l=0.15, grip_l='point',
        # Right arm cocked LOW & WIDE at chest/rib level holding Spartan tsinelas razor-flat for frisbee whip!
        hand_r_tgt=Vector((-0.305 - 0.014 * s1,  0.046 + 0.016 * c1, 0.562 + 0.016 * s2)),
        elbow_r_off=Vector((-0.29,  0.22, -0.10)),
        hand_aim_r=Vector((-0.82, -0.48,  0.06 + 0.08 * s2)),
        palm_r=Vector(( 0.12, -0.18,  0.97)),  # razor-flat horizontal frisbee slipper orientation!
        hand_curl_r=0.72, hand_spread_r=0.18, grip_r='slipper_grip',
        blink_l=0.0, blink_r=0.0,
        pouch_out_deg=7.0 + 2.0 * bob, pouch_back_deg=-3.0 * s1,
    )


def eval_tsinelas_equip(u):
    """
    4. AN_C06_Paeng_Tsinelas_Equip (1..24, non-loop):
      f1..f10  : Grabs his Spartan tsinelas slipper into right hand
      f12..f16 : Gives it one cocky SLAP against his left palm to check its weight!
      f18..f24 : Pulls crisply into Tumbang Preso side-arm throwing guard (matching HoldLoop f1)!
    """
    ready = eval_paeng_ready(0.0)
    hold0 = eval_tsinelas_hold_loop(0.0)

    grab_low = dict(
        pelvis_dx=-0.018, pelvis_dy=0.012, pelvis_dz=-0.095,
        pelvis_pitch=-14.0, pelvis_roll=6.0, pelvis_yaw=-14.0,
        spine_pitch=-14.0, spine_roll=6.0, spine_yaw=-16.0,
        head_pitch=-10.0, head_roll=9.0, head_yaw=-14.0,
        clav_lift_l=6.0, clav_lift_r=-4.0, clav_fwd_l=6.0, clav_fwd_r=10.0,
        foot_l_xy=( 0.132, -0.070), foot_r_xy=(-0.140,  0.068),
        foot_l_z=0.0, foot_r_z=0.0,
        foot_l_pitch=0.0, foot_r_pitch=0.0,
        foot_l_yaw=10.0, foot_r_yaw=-20.0,
        ball_l_flat=False, ball_r_flat=False,
        knee_l_bias=Vector(( 0.16, -0.39, -0.08)),
        knee_r_bias=Vector((-0.18, -0.39, -0.08)),
        hand_l_tgt=Vector(( 0.215, -0.155, 0.560)),
        elbow_l_off=Vector(( 0.24,  0.16, -0.12)),
        hand_aim_l=Vector((-0.10, -0.88, -0.45)),
        palm_l=Vector((-0.65, -0.25,  0.72)),
        hand_curl_l=0.10, hand_spread_l=0.45, grip_l='flat_palm',
        hand_r_tgt=Vector((-0.210, -0.145, 0.365)),
        elbow_r_off=Vector((-0.26,  0.16, -0.04)),
        hand_aim_r=Vector((-0.16, -0.68, -0.71)),
        palm_r=Vector(( 0.72, -0.22,  0.65)),
        hand_curl_r=0.72, hand_spread_r=0.18, grip_r='slipper_grip',
        pouch_out_deg=11.0, pouch_back_deg=4.0,
    )

    slap_wind = dict(
        pelvis_dx=-0.008, pelvis_dy=-0.006, pelvis_dz=-0.036,
        pelvis_pitch=-4.0, pelvis_roll=4.0, pelvis_yaw=-10.0,
        spine_pitch=2.0, spine_roll=4.0, spine_yaw=-12.0,
        head_pitch=8.0, head_roll=-7.0, head_yaw=10.0,
        clav_lift_l=12.0, clav_lift_r=18.0, clav_fwd_l=16.0, clav_fwd_r=-4.0,
        foot_l_xy=( 0.132, -0.085), foot_r_xy=(-0.145,  0.080),
        foot_l_z=0.0, foot_r_z=0.0,
        foot_l_pitch=0.0, foot_r_pitch=0.0,
        foot_l_yaw=10.0, foot_r_yaw=-26.0,
        ball_l_flat=False, ball_r_flat=False,
        knee_l_bias=Vector(( 0.16, -0.40, -0.07)),
        knee_r_bias=Vector((-0.20, -0.37, -0.07)),
        hand_l_tgt=Vector(( 0.088, -0.252, 0.605)),
        elbow_l_off=Vector(( 0.27,  0.08, -0.12)),
        hand_aim_l=Vector((-0.20, -0.92,  0.34)),
        palm_l=Vector((-0.78, -0.20,  0.58)),   # open left palm waiting for the cocky slipper slap!
        hand_curl_l=0.08, hand_spread_l=0.45, grip_l='flat_palm',
        hand_r_tgt=Vector((-0.235, -0.200, 0.680)),
        elbow_r_off=Vector((-0.28,  0.14, -0.10)),
        hand_aim_r=Vector(( 0.20, -0.88,  0.42)),
        palm_r=Vector(( 0.85, -0.20, -0.48)),
        hand_curl_r=0.72, hand_spread_r=0.18, grip_r='slipper_grip',
        pouch_out_deg=6.0, pouch_back_deg=-2.0,
    )

    slap_hit = dict(slap_wind)
    slap_hit["pelvis_dz"] = -0.056
    slap_hit["pelvis_yaw"] = 4.0
    slap_hit["spine_yaw"] = 6.0
    slap_hit["head_roll"] = -11.0
    slap_hit["head_pitch"] = 10.0
    slap_hit["clav_fwd_r"] = 22.0
    # Crisp smack against left palm (clear in front of chest, zero self-clip!)
    slap_hit["hand_l_tgt"] = Vector(( 0.072, -0.262, 0.595))
    slap_hit["hand_r_tgt"] = Vector((-0.036, -0.268, 0.605))
    slap_hit["hand_aim_r"] = Vector(( 0.45, -0.85,  0.26))
    slap_hit["palm_r"]     = Vector(( 0.78, -0.22, -0.58))
    slap_hit["pouch_out_deg"] = 9.0

    if u < 0.34:
        return blend_pose_dicts(ready, grab_low, smoothstep(u / 0.34))
    elif u < 0.50:
        return blend_pose_dicts(grab_low, slap_wind, ease_out_cubic((u - 0.34) / 0.16))
    elif u < 0.62:
        # Snappy cocky SLAP! (f12..f15)
        return blend_pose_dicts(slap_wind, slap_hit, ease_in_cubic((u - 0.50) / 0.12))
    elif u < 0.70:
        # Crisp 2-frame impact settle + cocky swagger!
        return slap_hit
    else:
        # Pull smoothly back into classic Tumbang Preso side-arm guard!
        s = smoothstep((u - 0.70) / 0.30)
        res = blend_pose_dicts(slap_hit, hold0, s)
        # Wide whip arc pulling right arm back outside right hip
        arc = math.sin(s * math.pi)
        res["hand_r_tgt"] = res["hand_r_tgt"] + Vector((-0.065 * arc, -0.020 * arc, 0.035 * arc))
        return res


def eval_tsinelas_throw(u):
    """
    6. AN_C06_Paeng_Tsinelas_Throw (1..30, non-loop):
    Explosive Tumbang Preso side-arm slipper hurl!
      f1..f6   : Coils deeper back right loading hips & shoulder
      f7..f13  : Snaps hips & torso violently forward while whipping right arm in a wide horizontal/diagonal
                 arc releasing at f12 (left foot planted solid, right foot pivoting hard on flat toe-ball!)
      f14..f22 : Big expressive follow-through across left shoulder + stepping right foot to catch balance
      f23..f30 : Bouncy scrappy recovery back to ready stance!
    (QA PANEL 4 at f13 -> u = 12/29 ~ 0.414!)
    """
    hold0 = eval_tsinelas_hold_loop(0.0)
    ready = eval_paeng_ready(0.0)

    coil = dict(
        pelvis_dx=-0.025, pelvis_dy=0.048, pelvis_dz=-0.105,
        pelvis_pitch=-12.0, pelvis_roll=8.0, pelvis_yaw=-36.0,
        spine_pitch=-8.0, spine_roll=9.0, spine_yaw=-26.0,
        head_pitch=12.0, head_roll=-8.0, head_yaw=54.0,
        clav_lift_l=14.0, clav_lift_r=16.0, clav_fwd_l=24.0, clav_fwd_r=-24.0,
        foot_l_xy=( 0.140, -0.130), foot_r_xy=(-0.160,  0.118),
        foot_l_z=0.0, foot_r_z=0.0,
        foot_l_pitch=0.0, foot_r_pitch=0.0,
        foot_l_yaw=12.0, foot_r_yaw=-48.0,
        ball_l_flat=False, ball_r_flat=False,
        knee_l_bias=Vector(( 0.14, -0.44, -0.04)),
        knee_r_bias=Vector((-0.26, -0.32, -0.04)),
        hand_l_tgt=Vector(( 0.120, -0.315, 0.650)),
        elbow_l_off=Vector(( 0.24,  0.02, -0.14)),
        hand_aim_l=Vector(( 0.04, -0.98,  0.14)),
        palm_l=Vector((-0.94, -0.10, -0.30)),
        hand_curl_l=0.40, hand_spread_l=0.15, grip_l='point',
        hand_r_tgt=Vector((-0.308,  0.132, 0.535)),
        elbow_r_off=Vector((-0.30,  0.24, -0.10)),
        hand_aim_r=Vector((-0.84, -0.42,  0.08)),
        palm_r=Vector(( 0.14, -0.20,  0.97)),
        hand_curl_r=0.74, hand_spread_r=0.18, grip_r='slipper_grip',
        pouch_out_deg=11.0, pouch_back_deg=-5.0,
    )

    # Peak follow-through just past release (f14..f22)
    follow_hi = dict(
        pelvis_dx=0.024, pelvis_dy=-0.055, pelvis_dz=-0.062,
        pelvis_pitch=-16.0, pelvis_roll=-9.0, pelvis_yaw=32.0,
        spine_pitch=-10.0, spine_roll=-11.0, spine_yaw=40.0,
        head_pitch=16.0, head_roll=9.0, head_yaw=-54.0,
        clav_lift_l=12.0, clav_lift_r=22.0, clav_fwd_l=-10.0, clav_fwd_r=24.0,
        foot_l_xy=( 0.145, -0.135), foot_r_xy=(-0.155,  0.105),
        foot_l_z=0.0, foot_r_z=0.024,          # right heel popped pivoting hard on grounded flat toe-ball!
        foot_l_pitch=0.0, foot_r_pitch=-22.0,
        foot_l_yaw=14.0, foot_r_yaw=14.0,
        ball_l_flat=False, ball_r_flat=True,
        knee_l_bias=Vector(( 0.16, -0.45, -0.04)),
        knee_r_bias=Vector((-0.14, -0.40, -0.08)),
        # Left arm flung wide-left as smooth athletic counter-torque (ZERO armpit pinch, HUGE TPS silhouette!)
        hand_l_tgt=Vector(( 0.288,  0.028, 0.618)),
        elbow_l_off=Vector(( 0.28,  0.18, -0.12)),
        hand_aim_l=Vector(( 0.84,  0.34, -0.42)),
        palm_l=Vector((-0.35, -0.78, -0.52)),
        hand_curl_l=0.12, hand_spread_l=0.88, grip_l='open',
        # Right arm wrapping expressively across mid-front-left (low flat-spin frisbee follow-through!)
        hand_r_tgt=Vector(( 0.142, -0.252, 0.652)),
        elbow_r_off=Vector((-0.24, -0.08, -0.11)),
        hand_aim_r=Vector(( 0.64, -0.68,  0.28)),
        palm_r=Vector(( 0.22, -0.28,  0.93)),
        hand_curl_r=0.06, hand_spread_r=0.95, grip_r='open',
        pouch_out_deg=15.0, pouch_back_deg=-9.0,
    )

    # Catch-balance recovery step (f18..f23): right foot steps wide-forward cleanly onto flat sole!
    catch_step = dict(follow_hi)
    catch_step["pelvis_dx"] = 0.008
    catch_step["pelvis_dy"] = -0.045
    catch_step["pelvis_dz"] = -0.072
    catch_step["pelvis_yaw"] = 18.0
    catch_step["spine_yaw"] = 22.0
    catch_step["head_yaw"] = -32.0
    catch_step["foot_r_xy"] = (-0.155, -0.045)
    catch_step["foot_r_z"] = 0.0
    catch_step["foot_r_pitch"] = 0.0
    catch_step["foot_r_yaw"] = -16.0
    catch_step["ball_r_flat"] = False
    catch_step["hand_l_tgt"] = Vector(( 0.265,  0.015, 0.595))
    catch_step["hand_r_tgt"] = Vector(( 0.055, -0.265, 0.705))

    if u < 0.20:
        # Deep whip coil (f1..f6)
        return blend_pose_dicts(hold0, coil, smoothstep(u / 0.20))

    elif u < 0.55:
        # EXPLOSIVE SIDE-ARM WHIP ARC (f7..f17; release at f12 => u=0.379, Panel 4 at f13 => u=0.414!)
        s = (u - 0.20) / 0.35
        se = ease_in_out_cubic(s)
        res = blend_pose_dicts(coil, follow_hi, ease_out_cubic(min(1.0, s * 1.15)))

        # Huge sweeping horizontal/diagonal whip arc anchored around lunging torso (Y=-0.08)!
        # At s=0 (f7): ang=-115 deg (far back-right)
        # At s=0.51 (f12 release): ang=-34 deg (extended wide-forward-right releasing slipper!)
        # At s=0.61 (f13 Panel 4): ang=-14 deg (long explosive downrange whip extension, slipper flying!)
        # At s=1.0 (f17): ang=+38 deg (wrapping expressively across high front-left!)
        ang = lerp(deg(-118.0), deg(40.0), se)
        rad = 0.328 + 0.036 * math.sin(s * math.pi)
        hx = -0.025 + rad * math.sin(ang)
        hy = -0.088 - rad * math.cos(ang)
        hz = lerp(0.538, 0.648, smoothstep(s)) - 0.016 * math.sin(s * math.pi)

        # Keep elbow driving cleanly WIDE outside the sweeping horizontal flat-spin whip line!
        el_ang = ang - deg(38.0)
        res["elbow_r_off"] = Vector((0.30 * math.sin(el_ang), -0.28 * math.cos(el_ang), -0.11))
        res["hand_r_tgt"] = Vector((hx, hy, hz))
        res["hand_aim_r"] = Vector((math.sin(ang + deg(14.0)), -math.cos(ang + deg(14.0)), 0.06 + 0.18 * se)).normalized()
        res["palm_r"] = Vector((0.16, -0.18, 0.97)).normalized()

        # Slipper release at f12 (u >= 0.375): fingers snap wide open!
        released = u >= 0.375
        res["grip_r"] = 'open' if released else 'slipper_grip'
        res["hand_curl_r"] = 0.05 if released else 0.74
        res["hand_spread_r"] = 0.96 if released else 0.18

        # Keep right foot toe-ball firmly grounded during pivot push-off!
        piv_t = smoothstep(clamp((s - 0.15) / 0.55))
        res["foot_r_pitch"] = lerp(0.0, -22.0, piv_t)
        res["foot_r_z"] = lerp(0.0, 0.024, piv_t)
        res["ball_r_flat"] = piv_t > 0.25
        return res

    elif u < 0.74:
        # Expressive follow-through & forward balance step with right foot (f18..f22)
        s = (u - 0.55) / 0.19
        res = blend_pose_dicts(follow_hi, catch_step, smoothstep(s))
        # Clean low foot arc during forward catch step -> lands flat at s=1.0!
        step_arc = math.sin(s * math.pi)
        res["foot_r_z"] = max(res["foot_r_z"], 0.048 * step_arc)
        res["ball_r_flat"] = s < 0.18
        return res

    else:
        # Bouncy scrappy recovery back to ready stance (f23..f30)!
        s = (u - 0.74) / 0.26
        res = blend_pose_dicts(catch_step, ready, smoothstep(s))
        res["pelvis_dz"] = min(-0.022, res["pelvis_dz"] + 0.020 * math.sin(s * math.pi))
        return res


# ===========================================================================
# SKILL 3 — BAHAY-BAHAYAN (Equip 24f, HoldLoop 48f, BuildCast 34f)
# Wide open-palm cardboard fort framing & explosive DOUBLE-PALM SHOVE!
# ===========================================================================
def eval_bahay_hold_loop(u):
    """
    8. AN_C06_Paeng_Bahay_HoldLoop (1..48, seamless 0.000000m loop!):
    Wide open-palm cardboard-holding/framing stance, shifting weight eagerly side-to-side
    like lining up where to prop his Bahay-Bahayan fort in the street!
    """
    w  = u * 2.0 * math.pi
    s1 = math.sin(w)
    c1 = math.cos(w)
    c2 = math.cos(2.0 * w)
    bob = 0.5 - 0.5 * c2

    return dict(
        pelvis_dx=0.036 * s1,                  # eager side-to-side architect weight shift!
        pelvis_dy=0.008 * c2,
        pelvis_dz=-0.064 + 0.015 * c2,
        pelvis_pitch=-8.0 - 1.5 * bob,
        pelvis_roll=-5.0 * s1,
        pelvis_yaw=8.0 * s1,
        spine_pitch=-5.0 - 1.5 * bob,
        spine_roll=-4.5 * s1,
        spine_yaw=9.0 * s1,
        head_pitch=10.0 + 1.5 * bob,
        head_roll=-9.5 * s1,                   # sizing up the street alignment!
        head_yaw=-10.0 * s1,
        clav_lift_l=14.0 + 3.0 * bob,
        clav_lift_r=14.0 + 3.0 * bob,
        clav_fwd_l=16.0,
        clav_fwd_r=16.0,
        foot_l_xy=( 0.152, -0.055),
        foot_r_xy=(-0.152,  0.052),
        foot_l_z=0.0, foot_r_z=0.0,
        foot_l_pitch=0.0, foot_r_pitch=0.0,
        foot_l_yaw=14.0, foot_r_yaw=-14.0,
        ball_l_flat=False, ball_r_flat=False,
        knee_l_bias=Vector(( 0.20, -0.40, -0.06)),
        knee_r_bias=Vector((-0.20, -0.40, -0.06)),
        # BOTH wide open palms framing the imaginary cardboard wall clearly outside torso!
        hand_l_tgt=Vector(( 0.248 + 0.026 * s1, -0.232 + 0.010 * c2, 0.648 + 0.018 * c2)),
        elbow_l_off=Vector(( 0.29,  0.08, -0.14)),
        hand_aim_l=Vector(( 0.10, -0.32,  0.94)),
        palm_l=Vector((-0.14, -0.96,  0.24)),  # flat palms facing forward framing the wall!
        hand_curl_l=0.06, hand_spread_l=0.45, grip_l='flat_palm',
        hand_r_tgt=Vector((-0.248 + 0.026 * s1, -0.232 + 0.010 * c2, 0.648 + 0.018 * c2)),
        elbow_r_off=Vector((-0.29,  0.08, -0.14)),
        hand_aim_r=Vector((-0.10, -0.32,  0.94)),
        palm_r=Vector(( 0.14, -0.96,  0.24)),
        hand_curl_r=0.06, hand_spread_r=0.45, grip_r='flat_palm',
        blink_l=0.0, blink_r=0.0,
        pouch_out_deg=6.0 + 2.5 * bob, pouch_back_deg=2.0 * c2,
    )


def eval_bahay_equip(u):
    """
    7. AN_C06_Paeng_Bahay_Equip (1..24, non-loop):
      f1..f14  : Lifts both hands wide apart at chest level framing an imaginary cardboard wall ahead
      f15..f24 : Drops knees bent into playful architect posture (matching Bahay_HoldLoop f1)!
    """
    ready = eval_paeng_ready(0.0)
    hold0 = eval_bahay_hold_loop(0.0)

    dip = dict(
        pelvis_dx=0.0, pelvis_dy=0.012, pelvis_dz=-0.068,
        pelvis_pitch=-10.0, pelvis_roll=0.0, pelvis_yaw=0.0,
        spine_pitch=-8.0, spine_roll=0.0, spine_yaw=0.0,
        head_pitch=8.0, head_roll=-4.0, head_yaw=0.0,
        clav_lift_l=4.0, clav_lift_r=4.0, clav_fwd_l=6.0, clav_fwd_r=6.0,
        foot_l_xy=( 0.145, -0.055), foot_r_xy=(-0.145,  0.052),
        foot_l_z=0.0, foot_r_z=0.0,
        foot_l_pitch=0.0, foot_r_pitch=0.0,
        foot_l_yaw=13.0, foot_r_yaw=-14.0,
        ball_l_flat=False, ball_r_flat=False,
        knee_l_bias=Vector(( 0.19, -0.40, -0.06)),
        knee_r_bias=Vector((-0.19, -0.40, -0.06)),
        hand_l_tgt=Vector(( 0.245, -0.145, 0.515)),
        elbow_l_off=Vector(( 0.27,  0.16, -0.12)),
        hand_aim_l=Vector(( 0.14, -0.68, -0.72)),
        palm_l=Vector((-0.40, -0.88, -0.25)),
        hand_curl_l=0.10, hand_spread_l=0.45, grip_l='flat_palm',
        hand_r_tgt=Vector((-0.245, -0.145, 0.515)),
        elbow_r_off=Vector((-0.27,  0.16, -0.12)),
        hand_aim_r=Vector((-0.14, -0.68, -0.72)),
        palm_r=Vector(( 0.40, -0.88, -0.25)),
        hand_curl_r=0.10, hand_spread_r=0.45, grip_r='flat_palm',
        pouch_out_deg=7.0, pouch_back_deg=3.0,
    )

    frame_high = dict(hold0)
    frame_high["pelvis_dz"] = -0.028
    frame_high["pelvis_pitch"] = -4.0
    frame_high["spine_pitch"] = 3.0
    frame_high["head_pitch"] = 14.0
    frame_high["clav_lift_l"] = 22.0
    frame_high["clav_lift_r"] = 22.0
    frame_high["hand_l_tgt"] = Vector(( 0.268, -0.228, 0.728))
    frame_high["hand_r_tgt"] = Vector((-0.268, -0.228, 0.728))

    if u < 0.26:
        return blend_pose_dicts(ready, dip, smoothstep(u / 0.26))
    elif u < 0.62:
        s = (u - 0.26) / 0.36
        res = blend_pose_dicts(dip, frame_high, ease_out_cubic(s))
        over = clamp(ease_out_back(s, s=1.15), 0.0, 1.05)
        z_hi = lerp(dip["hand_l_tgt"].z, frame_high["hand_l_tgt"].z, over)
        res["hand_l_tgt"] = Vector((res["hand_l_tgt"].x, res["hand_l_tgt"].y, z_hi))
        res["hand_r_tgt"] = Vector((res["hand_r_tgt"].x, res["hand_r_tgt"].y, z_hi))
        return res
    else:
        return blend_pose_dicts(frame_high, hold0, smoothstep((u - 0.62) / 0.38))


def eval_bahay_build_cast(u):
    """
    9. AN_C06_Paeng_Bahay_BuildCast (1..34, non-loop):
      f1..f9   : Dips low gathering weight with wide palms loaded back near ribs
      f10..f16 : Heaves both palms forward and upward in a big playful DOUBLE-PALM SHOVE!
      f17..f23 : Braces with a proud right-foot stomp planting the fort upright into the street!
      f24..f34 : Snaps cleanly back to ready stance!
    (QA PANEL 5 at f14 -> u = 13/33 ~ 0.394!)
    """
    hold0 = eval_bahay_hold_loop(0.0)
    ready = eval_paeng_ready(0.0)

    gather_low = dict(
        pelvis_dx=0.0, pelvis_dy=0.048, pelvis_dz=-0.148,
        pelvis_pitch=-18.0, pelvis_roll=0.0, pelvis_yaw=0.0,
        spine_pitch=-16.0, spine_roll=0.0, spine_yaw=0.0,
        head_pitch=14.0, head_roll=-4.0, head_yaw=0.0,
        clav_lift_l=4.0, clav_lift_r=4.0, clav_fwd_l=-8.0, clav_fwd_r=-8.0,
        foot_l_xy=( 0.155, -0.065), foot_r_xy=(-0.155,  0.075),
        foot_l_z=0.0, foot_r_z=0.0,
        foot_l_pitch=0.0, foot_r_pitch=0.0,
        foot_l_yaw=14.0, foot_r_yaw=-16.0,
        ball_l_flat=False, ball_r_flat=False,
        knee_l_bias=Vector(( 0.24, -0.42,  0.00)),
        knee_r_bias=Vector((-0.24, -0.42,  0.00)),
        # Loaded back & low outside ribs ready to heave upward-forward!
        hand_l_tgt=Vector(( 0.220, -0.170, 0.505)),
        elbow_l_off=Vector(( 0.28,  0.18, -0.10)),
        hand_aim_l=Vector(( 0.08, -0.35,  0.93)),
        palm_l=Vector((-0.14, -0.95,  0.28)),
        hand_curl_l=0.08, hand_spread_l=0.45, grip_l='flat_palm',
        hand_r_tgt=Vector((-0.220, -0.170, 0.505)),
        elbow_r_off=Vector((-0.28,  0.18, -0.10)),
        hand_aim_r=Vector((-0.08, -0.35,  0.93)),
        palm_r=Vector(( 0.14, -0.95,  0.28)),
        hand_curl_r=0.08, hand_spread_r=0.45, grip_r='flat_palm',
        pouch_out_deg=13.0, pouch_back_deg=4.0,
    )

    # EXPLOSIVE DOUBLE-PALM SHOVE FORWARD & UPWARD! (Peak f14 -> u=0.394, Panel 5!)
    shove_peak = dict(
        pelvis_dx=0.006, pelvis_dy=-0.078, pelvis_dz=-0.058,
        pelvis_pitch=-14.0, pelvis_roll=-2.0, pelvis_yaw=5.0,
        spine_pitch=6.0, spine_roll=-2.0, spine_yaw=4.0,    # proud chest heave propping fort upright!
        head_pitch=18.0, head_roll=-5.0, head_yaw=-4.0,     # beaming proud upward look!
        clav_lift_l=18.0, clav_lift_r=18.0, clav_fwd_l=24.0, clav_fwd_r=24.0,
        foot_l_xy=( 0.155, -0.135), foot_r_xy=(-0.160,  0.115),
        foot_l_z=0.0, foot_r_z=0.022,                       # back heel lifting driving powerfully forward!
        foot_l_pitch=0.0, foot_r_pitch=-18.0,
        foot_l_yaw=14.0, foot_r_yaw=-16.0,
        ball_l_flat=False, ball_r_flat=True,
        knee_l_bias=Vector(( 0.20, -0.46, -0.06)),
        knee_r_bias=Vector((-0.20, -0.40, -0.08)),
        # Crisp wide flat double-palm shove pressing firmly forward-upward!
        hand_l_tgt=Vector(( 0.215, -0.348, 0.728)),
        elbow_l_off=Vector(( 0.27,  0.02, -0.14)),
        hand_aim_l=Vector(( 0.06, -0.22,  0.97)),
        palm_l=Vector((-0.06, -0.97,  0.22)),               # flat shoving palm pressing cardboard wall!
        hand_curl_l=0.04, hand_spread_l=0.58, grip_l='flat_palm',
        hand_r_tgt=Vector((-0.215, -0.348, 0.728)),
        elbow_r_off=Vector((-0.27,  0.02, -0.14)),
        hand_aim_r=Vector((-0.06, -0.22,  0.97)),
        palm_r=Vector(( 0.06, -0.97,  0.22)),
        hand_curl_r=0.04, hand_spread_r=0.58, grip_r='flat_palm',
        pouch_out_deg=11.0, pouch_back_deg=-7.0,
    )

    stomp_lift = dict(shove_peak)
    stomp_lift["pelvis_dx"] = 0.022
    stomp_lift["pelvis_dy"] = -0.048
    stomp_lift["pelvis_dz"] = -0.056
    stomp_lift["foot_r_xy"] = (-0.165, -0.045)
    stomp_lift["foot_r_z"]  = 0.095
    stomp_lift["foot_r_pitch"] = 8.0
    stomp_lift["ball_r_flat"] = False
    stomp_lift["knee_r_bias"] = Vector((-0.22, -0.44, 0.14))
    stomp_lift["hand_l_tgt"] = Vector(( 0.232, -0.275, 0.720))
    stomp_lift["hand_r_tgt"] = Vector((-0.232, -0.275, 0.720))

    # PROUD RIGHT-FOOT STOMP BRACE!
    stomp_land = dict(shove_peak)
    stomp_land["pelvis_dx"] = -0.010
    stomp_land["pelvis_dy"] = -0.045
    stomp_land["pelvis_dz"] = -0.092
    stomp_land["pelvis_pitch"] = -12.0
    stomp_land["spine_pitch"] = 4.0
    stomp_land["head_pitch"] = 14.0
    stomp_land["head_roll"] = 7.0
    stomp_land["foot_l_xy"] = ( 0.155, -0.050)
    stomp_land["foot_r_xy"] = (-0.165, -0.115)
    stomp_land["foot_r_z"]  = 0.0
    stomp_land["foot_r_pitch"] = 0.0
    stomp_land["foot_r_yaw"] = -18.0
    stomp_land["ball_r_flat"] = False
    stomp_land["knee_r_bias"] = Vector((-0.22, -0.46, -0.04))
    stomp_land["hand_l_tgt"] = Vector(( 0.238, -0.268, 0.680))
    stomp_land["hand_r_tgt"] = Vector((-0.238, -0.268, 0.680))
    stomp_land["pouch_out_deg"] = 14.0
    stomp_land["pouch_back_deg"] = 6.0

    if u < 0.24:
        # Low anticipation dip (f1..f9)
        return blend_pose_dicts(hold0, gather_low, smoothstep(u / 0.24))
    elif u < 0.42:
        # Explosive DOUBLE-PALM SHOVE forward & upward! (f10..f15; peak f14 => u=0.394!)
        s = (u - 0.24) / 0.18
        return blend_pose_dicts(gather_low, shove_peak, ease_out_cubic(s))
    elif u < 0.50:
        # Crisp shove hold & lift right knee for proud stomp (f15..f18)
        return blend_pose_dicts(shove_peak, stomp_lift, smoothstep((u - 0.42) / 0.08))
    elif u < 0.58:
        # PROUD RIGHT-FOOT STOMP IMPACT (f18..f20)!
        return blend_pose_dicts(stomp_lift, stomp_land, ease_in_cubic((u - 0.50) / 0.08))
    elif u < 0.67:
        # Proud braced hold (f20..f23)
        return stomp_land
    else:
        # Snaps cleanly & bouncily back to ready (f24..f34)
        s = (u - 0.67) / 0.33
        res = blend_pose_dicts(stomp_land, ready, smoothstep(s))
        res["pelvis_dz"] = min(-0.022, res["pelvis_dz"] + 0.018 * math.sin(s * math.pi))
        return res


# ===========================================================================
# SHARED TARGET CLIP (Portable across ALL 12 Canonical Youngstars!)
# Skirt-safe (C05_Oriang, C07_Kikay, C01_Narda) & pouch_swing-safe!
# ===========================================================================
def eval_target_tumbang_preso_knockback(u):
    """
    10. AN_C06_Paeng_Target_TumbangPreso_Knockback (1..36, non-loop, proportional=True!):
    Blasted backward by Paeng's Tumbang Preso slipper shockwave!
      f1..f7   : Violent backward chest jolt on impact (startled wince, arms flung wide!)
      f8..f21  : Arms flung wide WINDMILLING wildly to stay upright while stumbling back onto heels!
      f22..f29 : Wide-legged low braking skid arresting backward slide!
      f30..f36 : Shaking it off back to upright grounded ready stance!
    (QA PANEL 6 at f12 -> u = 11/35 ~ 0.314!)
    """
    ready = eval_shared_ready(0.0)

    # Impact chest jolt (f5..f7)
    impact_jolt = dict(
        proportional=True,
        pelvis_dx=0.008, pelvis_dy=0.062, pelvis_dz=-0.056,
        pelvis_pitch=16.0, pelvis_roll=-4.0, pelvis_yaw=-8.0,
        spine_pitch=24.0, spine_roll=-5.0, spine_yaw=-10.0,   # violent backward chest recoil!
        head_pitch=22.0, head_roll=10.0, head_yaw=10.0,       # chin jolted up!
        clav_lift_l=24.0, clav_lift_r=24.0, clav_fwd_l=-16.0, clav_fwd_r=-16.0,
        foot_l_xy=( 0.140, -0.050), foot_r_xy=(-0.145,  0.075),
        foot_l_z=0.001, foot_r_z=0.001,
        foot_l_pitch=10.0, foot_r_pitch=8.0,                  # rocking back onto heels!
        foot_l_yaw=12.0, foot_r_yaw=-14.0,
        ball_l_flat=False, ball_r_flat=False,
        knee_l_bias=Vector(( 0.18, -0.40, -0.06)),
        knee_r_bias=Vector((-0.18, -0.40, -0.06)),
        hand_l_tgt=Vector(( 0.280, -0.105, 0.720)),
        elbow_l_off=Vector(( 0.28,  0.14, -0.16)),
        hand_aim_l=Vector(( 0.78, -0.30,  0.54)),
        palm_l=Vector((-0.30, -0.82, -0.48)),
        hand_curl_l=0.05, hand_spread_l=0.98, grip_l='open',
        hand_r_tgt=Vector((-0.280, -0.105, 0.720)),
        elbow_r_off=Vector((-0.28,  0.14, -0.16)),
        hand_aim_r=Vector((-0.78, -0.30,  0.54)),
        palm_r=Vector(( 0.30, -0.82, -0.48)),
        hand_curl_r=0.05, hand_spread_r=0.98, grip_r='open',
        blink_l=0.75, blink_r=0.75,
        pouch_out_deg=12.0, pouch_back_deg=-13.0,
        skirt_billow=18.0, skirt_swish_yaw=-8.0,
        skirt_wave_phase=0.8, skirt_wave_amp=4.5,
        skirt_wind_xy=(0.0, -7.0),                            # skirt trails forward as body blasts back!
    )

    # Wide-legged low braking skid (f22..f29)
    brake_skid = dict(
        proportional=True,
        pelvis_dx=0.0, pelvis_dy=0.092, pelvis_dz=-0.125,
        pelvis_pitch=-14.0, pelvis_roll=2.0, pelvis_yaw=4.0,
        spine_pitch=-12.0, spine_roll=2.0, spine_yaw=-4.0,    # leaning forward digging heels/soles in!
        head_pitch=16.0, head_roll=-6.0, head_yaw=2.0,
        clav_lift_l=14.0, clav_lift_r=14.0, clav_fwd_l=12.0, clav_fwd_r=12.0,
        foot_l_xy=( 0.172, -0.075), foot_r_xy=(-0.172,  0.145),
        foot_l_z=0.0, foot_r_z=0.0,
        foot_l_pitch=0.0, foot_r_pitch=0.0,
        foot_l_yaw=16.0, foot_r_yaw=-18.0,
        ball_l_flat=False, ball_r_flat=False,
        knee_l_bias=Vector(( 0.22, -0.42, -0.04)),
        knee_r_bias=Vector((-0.22, -0.40, -0.04)),
        hand_l_tgt=Vector(( 0.258, -0.195, 0.545)),
        elbow_l_off=Vector(( 0.28,  0.14, -0.14)),
        hand_aim_l=Vector(( 0.45, -0.78, -0.42)),
        palm_l=Vector((-0.24, -0.30, -0.92)),
        hand_curl_l=0.08, hand_spread_l=0.92, grip_l='open',
        hand_r_tgt=Vector((-0.258, -0.195, 0.545)),
        elbow_r_off=Vector((-0.28,  0.14, -0.14)),
        hand_aim_r=Vector((-0.45, -0.78, -0.42)),
        palm_r=Vector(( 0.24, -0.30, -0.92)),
        hand_curl_r=0.08, hand_spread_r=0.92, grip_r='open',
        blink_l=0.15, blink_r=0.15,
        pouch_out_deg=14.0, pouch_back_deg=7.0,
        skirt_billow=15.0, skirt_swish_yaw=5.0,
        skirt_wave_phase=3.6, skirt_wave_amp=3.5,
        skirt_wind_xy=(0.0, 4.0),
    )

    if u < 0.17:
        # Violent sudden backward chest jolt (f1..f7)
        s = ease_out_cubic(u / 0.17)
        return blend_pose_dicts(ready, impact_jolt, s)

    elif u < 0.58:
        # Wild arms-wide windmilling stumble back onto heels (f8..f21; Panel 6 at f12 => u=0.314!)
        s = (u - 0.17) / 0.41
        env = math.sin(s * math.pi)
        # 1.25 crisp windmill revolutions across the stumble window, centered so f12 (s=0.351) hits PEAK asymmetry!
        # At f12: phi = pi/2 -> sl=+1.0 (left arm HIGH-WIDE-OUT-LEFT), sr=-1.0 (right arm LOW-WIDE-OUT-RIGHT)!
        phi = (s - 0.351) * 2.40 * math.pi + math.pi * 0.5
        sl = math.sin(phi)
        cl = math.cos(phi)
        sr = -sl
        cr = -cl

        # Alternating heel-stumble slide back cleanly grounded!
        stumble_w = math.sin(s * 2.0 * math.pi)
        fl_y = lerp(-0.050,  0.040, smoothstep(s)) - 0.032 * max(0.0,  stumble_w)
        fr_y = lerp( 0.075,  0.145, smoothstep(s)) - 0.032 * max(0.0, -stumble_w)
        # Grounded heels: planted sliding heel kisses Z=0.000m cleanly while stepping foot stumbles back!
        heel_l_p = 10.0 * max(0.0,  stumble_w) + 5.0 * (1.0 - abs(stumble_w))
        heel_r_p = 10.0 * max(0.0, -stumble_w) + 5.0 * (1.0 - abs(stumble_w))
        heel_l_z = 0.001 + 0.016 * max(0.0,  stumble_w)
        heel_r_z = 0.001 + 0.016 * max(0.0, -stumble_w)

        # Wide safe windmill targets (always |X| >= 0.255m outside shoulders -> ZERO torso/head/skirt clip!)
        hl_tgt = Vector(( 0.275 + 0.024 * sl, -0.095 + 0.085 * cl, 0.655 + 0.125 * sl))
        hr_tgt = Vector((-0.275 + 0.024 * sr, -0.095 + 0.085 * cr, 0.655 + 0.125 * sr))

        wm = dict(
            proportional=True,
            pelvis_dx=-0.026 * sl,
            pelvis_dy=lerp(0.062, 0.118, smoothstep(s)),
            pelvis_dz=-0.072 - 0.022 * env,
            pelvis_pitch=lerp(15.0, 2.0, smoothstep(s)) + 5.0 * env,
            pelvis_roll=-8.0 * sl,
            pelvis_yaw=11.0 * cl,
            spine_pitch=lerp(22.0, 4.0, smoothstep(s)) + 6.0 * env,
            spine_roll=-10.0 * sl,
            spine_yaw=-14.0 * cl,
            head_pitch=18.0 * (1.0 - 0.5 * s),
            head_roll=12.0 * sl,
            head_yaw=16.0 * cl,
            clav_lift_l=20.0 + 10.0 * sl,
            clav_lift_r=20.0 + 10.0 * sr,
            clav_fwd_l=-8.0 + 8.0 * cl,
            clav_fwd_r=-8.0 + 8.0 * cr,
            foot_l_xy=( 0.155, fl_y),
            foot_r_xy=(-0.155, fr_y),
            foot_l_z=heel_l_z,
            foot_r_z=heel_r_z,
            foot_l_pitch=heel_l_p,
            foot_r_pitch=heel_r_p,
            foot_l_yaw=14.0 + 5.0 * max(0.0, stumble_w),
            foot_r_yaw=-14.0 - 5.0 * max(0.0, -stumble_w),
            ball_l_flat=False, ball_r_flat=False,
            knee_l_bias=Vector(( 0.20, -0.42, -0.04)),
            knee_r_bias=Vector((-0.20, -0.42, -0.04)),
            hand_l_tgt=hl_tgt,
            elbow_l_off=Vector(( 0.29,  0.14 - 0.06 * cl, -0.16)),
            hand_aim_l=Vector(( 0.78, -0.22 + 0.30 * cl,  0.48 * sl)).normalized(),
            palm_l=Vector((-0.24, -0.78, -0.58)).normalized(),
            hand_curl_l=0.04, hand_spread_l=0.98, grip_l='open',
            hand_r_tgt=hr_tgt,
            elbow_r_off=Vector((-0.29,  0.14 - 0.06 * cr, -0.16)),
            hand_aim_r=Vector((-0.78, -0.22 + 0.30 * cr,  0.48 * sr)).normalized(),
            palm_r=Vector(( 0.24, -0.78, -0.58)).normalized(),
            hand_curl_r=0.04, hand_spread_r=0.98, grip_r='open',
            blink_l=0.45 * (1.0 - s), blink_r=0.45 * (1.0 - s),
            pouch_out_deg=13.0 + 4.0 * env, pouch_back_deg=-12.0 * (1.0 - 0.5 * s),
            skirt_billow=19.0 + 3.0 * env,
            skirt_swish_yaw=11.0 * cl,
            skirt_wave_phase=0.8 + s * 4.5, skirt_wave_amp=5.0,
            skirt_wind_xy=(3.0 * sl, -7.0 * (1.0 - 0.4 * s)),
        )
        # Smooth entry from impact_jolt and exit toward brake_skid
        if s < 0.16:
            return blend_pose_dicts(impact_jolt, wm, smoothstep(s / 0.16))
        elif s > 0.80:
            return blend_pose_dicts(wm, brake_skid, smoothstep((s - 0.80) / 0.20))
        return wm

    elif u < 0.79:
        # Wide-legged low braking skid settling solid onto flat soles (f22..f29)
        s = (u - 0.58) / 0.21
        res = dict(brake_skid)
        # Subtle skid slide deceleration
        res["pelvis_dy"] = lerp(0.105, 0.072, ease_out_cubic(s))
        res["pelvis_dz"] = -0.125 - 0.010 * math.sin(s * math.pi)
        return res

    else:
        # Shaking it off back to upright ready recovery (f30..f36)!
        s = (u - 0.79) / 0.21
        res = blend_pose_dicts(brake_skid, ready, smoothstep(s))
        # Quick cheeky shake-it-off head wiggle that damps cleanly to 0 at u=1.0!
        shake = math.sin(s * 2.5 * math.pi) * (1.0 - s) * 18.0
        res["head_yaw"] = res["head_yaw"] + shake
        res["head_roll"] = res["head_roll"] - 0.35 * shake
        return res


# ---------------------------------------------------------------------------
# Clip Registries & Exportable Evaluator Getters (for Unity multi-kid exporter!)
# Tuple: (action_name, n_frames, eval_fn, is_loop, check_all_frames_grounded)
# ---------------------------------------------------------------------------
PAENG_CLIPS = [
    ("AN_C06_Paeng_Gagamba_Equip",     24, eval_gagamba_equip,     False, True),
    ("AN_C06_Paeng_Gagamba_HoldLoop",  48, eval_gagamba_hold_loop, True,  True),
    ("AN_C06_Paeng_Gagamba_Place",     32, eval_gagamba_place,     False, True),
    ("AN_C06_Paeng_Tsinelas_Equip",    24, eval_tsinelas_equip,    False, True),
    ("AN_C06_Paeng_Tsinelas_HoldLoop", 48, eval_tsinelas_hold_loop,True,  True),
    ("AN_C06_Paeng_Tsinelas_Throw",    30, eval_tsinelas_throw,    False, True),
    ("AN_C06_Paeng_Bahay_Equip",       24, eval_bahay_equip,       False, True),
    ("AN_C06_Paeng_Bahay_HoldLoop",    48, eval_bahay_hold_loop,   True,  True),
    ("AN_C06_Paeng_Bahay_BuildCast",   34, eval_bahay_build_cast,  False, True),
]

TARGET_CLIPS = [
    ("AN_C06_Paeng_Target_TumbangPreso_Knockback", 36, eval_target_tumbang_preso_knockback, False, True),
]


def get_paeng_action_evaluators():
    """Return {action_name: (n_frames, eval_fn, is_loop)} for all 9 C06_Paeng hero skill clips."""
    return {name: (n_f, fn, loop) for name, n_f, fn, loop, _ in PAENG_CLIPS}


def get_shared_target_evaluators():
    """Return {action_name: (n_frames, eval_fn, is_loop)} for shared target clips portable to all 12 Youngstars."""
    return {name: (n_f, fn, loop) for name, n_f, fn, loop, _ in TARGET_CLIPS}


# ---------------------------------------------------------------------------
# Baking + Programmatic Self-QA Engine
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
    )


# ---------------------------------------------------------------------------
# Stylized Showcase Props for Paeng QA Contact Sheet (COL_Props_Paeng)
# 1. Posporo Matchbox + Bamboo Tingting Stick (Gagamba)
# 2. Iconic White/Blue/Red Spartan Tsinelas Slipper (Tumbang Preso)
# 3. Corrugated Cardboard Bahay-Bahayan Fort Panel (Bahay-Bahayan)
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


def build_gagamba_matchbox_and_tingting(col_props):
    """Build authentic Philippine Posporo matchbox (slightly open tray) + slender bamboo tingting stick."""
    mat_sleeve = make_principled_mat("MAT_Posporo_RedSleeve", (0.86, 0.14, 0.10), roughness=0.55)
    mat_tray   = make_principled_mat("MAT_Posporo_YellowTray", (0.96, 0.78, 0.18), roughness=0.60)
    mat_strike = make_principled_mat("MAT_Posporo_StrikeBrown", (0.28, 0.13, 0.08), roughness=0.82)
    mat_stick  = make_principled_mat("MAT_Tingting_Bamboo", (0.76, 0.62, 0.30), roughness=0.58)
    mat_spider = make_principled_mat("MAT_Gagamba_Spider", (0.14, 0.08, 0.04), roughness=0.35, coat=0.4)

    root = bpy.data.objects.new("PROP_Gagamba_Root", None)
    root.empty_display_type = 'PLAIN_AXES'
    root.empty_display_size = 0.04
    link_exclusively(root, col_props)

    # Outer red Posporo sleeve
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Diagonal((MATCHBOX_L, MATCHBOX_W, MATCHBOX_H, 1.0)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me_sl = bpy.data.meshes.new("SM_Prop_Matchbox_Sleeve")
    bm.to_mesh(me_sl)
    bm.free()
    me_sl.materials.append(mat_sleeve)
    ob_sl = bpy.data.objects.new("SM_Prop_Matchbox_Sleeve", me_sl)
    link_exclusively(ob_sl, col_props)
    ob_sl.parent = root

    # Slightly slid-open yellow inner tray + tiny dark spider peeking
    bm = bmesh.new()
    bmesh.ops.create_cube(
        bm, size=1.0,
        matrix=Matrix.Translation((MATCHBOX_L * 0.34, 0.0, 0.0)) @
               Matrix.Diagonal((MATCHBOX_L * 0.88, MATCHBOX_W * 0.88, MATCHBOX_H * 0.82, 1.0))
    )
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me_tr = bpy.data.meshes.new("SM_Prop_Matchbox_Tray")
    bm.to_mesh(me_tr)
    bm.free()
    me_tr.materials.append(mat_tray)
    ob_tr = bpy.data.objects.new("SM_Prop_Matchbox_Tray", me_tr)
    link_exclusively(ob_tr, col_props)
    ob_tr.parent = root

    # Dark striker strip along long edge
    bm = bmesh.new()
    bmesh.ops.create_cube(
        bm, size=1.0,
        matrix=Matrix.Translation((0.0, -MATCHBOX_W * 0.505, 0.0)) @
               Matrix.Diagonal((MATCHBOX_L * 0.94, 1.8 * MM, MATCHBOX_H * 0.72, 1.0))
    )
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me_st = bpy.data.meshes.new("SM_Prop_Matchbox_Strike")
    bm.to_mesh(me_st)
    bm.free()
    me_st.materials.append(mat_strike)
    ob_st = bpy.data.objects.new("SM_Prop_Matchbox_Strike", me_st)
    link_exclusively(ob_st, col_props)
    ob_st.parent = root

    # Tiny stylized fighting spider perched on tray lip
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=5.5 * MM, matrix=Matrix.Translation((MATCHBOX_L * 0.58, 0.0, MATCHBOX_H * 0.52)))
    for f in bm.faces:
        f.smooth = True
    me_sp = bpy.data.meshes.new("SM_Prop_Gagamba_Mini")
    bm.to_mesh(me_sp)
    bm.free()
    me_sp.materials.append(mat_spider)
    ob_sp = bpy.data.objects.new("SM_Prop_Gagamba_Mini", me_sp)
    link_exclusively(ob_sp, col_props)
    ob_sp.parent = root

    # Slender bamboo tingting stick resting cleanly across/beside the matchbox
    bm = bmesh.new()
    rot_y = Euler((0.0, deg(82.0), deg(14.0)), 'XYZ').to_matrix().to_4x4()
    bmesh.ops.create_cone(
        bm, cap_ends=True, cap_tris=False, segments=10,
        radius1=TINGTING_RAD, radius2=TINGTING_RAD * 0.55, depth=TINGTING_LEN,
        matrix=Matrix.Translation((0.015, -0.012, MATCHBOX_H * 0.85)) @ rot_y
    )
    for f in bm.faces:
        f.smooth = True
    me_tk = bpy.data.meshes.new("SM_Prop_Tingting_Stick")
    bm.to_mesh(me_tk)
    bm.free()
    me_tk.materials.append(mat_stick)
    ob_tk = bpy.data.objects.new("SM_Prop_Tingting_Stick", me_tk)
    link_exclusively(ob_tk, col_props)
    ob_tk.parent = root

    return root


def build_spartan_tsinelas(col_props):
    """Build iconic Filipino Spartan rubber tsinelas (white footbed, blue sole, bright red V-strap!)."""
    mat_top   = make_principled_mat("MAT_Tsinelas_WhiteTop",  (0.95, 0.95, 0.92), roughness=0.52)
    mat_sole  = make_principled_mat("MAT_Tsinelas_BlueSole",  (0.08, 0.34, 0.86), roughness=0.62)
    mat_strap = make_principled_mat("MAT_Tsinelas_RedStrap",  (0.90, 0.14, 0.14), roughness=0.40, coat=0.25)

    pivot = bpy.data.objects.new("PROP_Tsinelas_Pivot", None)
    pivot.empty_display_type = 'PLAIN_AXES'
    pivot.empty_display_size = 0.04
    link_exclusively(pivot, col_props)

    # Rounded slipper footbed (origin near heel grip end, extends forward along +Y!)
    bm = bmesh.new()
    n_seg = 24
    half_l = SLIPPER_LEN * 0.5
    half_w = SLIPPER_W * 0.5
    ring_bot, ring_mid, ring_top = [], [], []
    for i in range(n_seg):
        a = 2.0 * math.pi * i / n_seg
        # Slightly wider toe end (+Y) than heel end (-Y)
        s = math.sin(a)
        c = math.cos(a)
        taper = 1.0 + 0.16 * s
        x = half_w * taper * c
        y = half_l * (s + 0.72)    # heel sits near y = -0.025, toe extends to y = +0.165!
        ring_bot.append(bm.verts.new((x, y, -SLIPPER_THICK * 0.5)))
        ring_mid.append(bm.verts.new((x, y,  0.0)))
        ring_top.append(bm.verts.new((x, y,  SLIPPER_THICK * 0.5)))

    for i in range(n_seg):
        ni = (i + 1) % n_seg
        f1 = bm.faces.new((ring_bot[i], ring_bot[ni], ring_mid[ni], ring_mid[i]))
        f1.material_index = 1
        f1.smooth = True
        f2 = bm.faces.new((ring_mid[i], ring_mid[ni], ring_top[ni], ring_top[i]))
        f2.material_index = 0
        f2.smooth = True

    f_top = bm.faces.new(ring_top)
    f_top.material_index = 0
    f_bot = bm.faces.new(list(reversed(ring_bot)))
    f_bot.material_index = 1
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me_sl = bpy.data.meshes.new("SM_Prop_Tsinelas_Sole")
    bm.to_mesh(me_sl)
    bm.free()
    me_sl.materials.append(mat_top)
    me_sl.materials.append(mat_sole)
    ob_sl = bpy.data.objects.new("SM_Prop_Tsinelas_Sole", me_sl)
    link_exclusively(ob_sl, col_props)
    ob_sl.parent = pivot

    # Iconic bright red V-strap arch on top of footbed
    bm = bmesh.new()
    toe_post = Vector((0.0, half_l * 1.32, SLIPPER_THICK * 0.5 + 16.0 * MM))
    for sx in (-1.0, 1.0):
        anchor = Vector((sx * half_w * 0.85, half_l * 0.52, SLIPPER_THICK * 0.45))
        seg_v = toe_post - anchor
        rot_q = Vector((0, 0, 1)).rotation_difference(seg_v.normalized())
        mid = (anchor + toe_post) * 0.5 + Vector((0.0, 0.0, 5.0 * MM))
        bmesh.ops.create_cone(
            bm, cap_ends=True, cap_tris=False, segments=10,
            radius1=5.5 * MM, radius2=4.5 * MM, depth=seg_v.length,
            matrix=Matrix.Translation(mid) @ rot_q.to_matrix().to_4x4()
        )
    # Toe-thong post
    bmesh.ops.create_cone(
        bm, cap_ends=True, cap_tris=False, segments=10,
        radius1=4.5 * MM, radius2=4.5 * MM, depth=18.0 * MM,
        matrix=Matrix.Translation((0.0, half_l * 1.32, SLIPPER_THICK * 0.5 + 8.0 * MM))
    )
    for f in bm.faces:
        f.smooth = True
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me_st = bpy.data.meshes.new("SM_Prop_Tsinelas_Strap")
    bm.to_mesh(me_st)
    bm.free()
    me_st.materials.append(mat_strap)
    ob_st = bpy.data.objects.new("SM_Prop_Tsinelas_Strap", me_st)
    link_exclusively(ob_st, col_props)
    ob_st.parent = pivot

    return pivot


def build_bahay_cardboard_panel(col_props):
    """Stylized corrugated cardboard Bahay-Bahayan fort wall w/ packing tape stripes & cutout window."""
    mat_card = make_principled_mat("MAT_Bahay_Cardboard", (0.64, 0.46, 0.28), roughness=0.86)
    mat_tape = make_principled_mat("MAT_Bahay_PackingTape", (0.86, 0.74, 0.44), roughness=0.35, coat=0.35)
    mat_draw = make_principled_mat("MAT_Bahay_MarkerBlue", (0.14, 0.32, 0.76), roughness=0.72)

    root = bpy.data.objects.new("PROP_BahayCardboard_Root", None)
    root.empty_display_type = 'PLAIN_AXES'
    root.empty_display_size = 0.06
    link_exclusively(root, col_props)

    # Main corrugated cardboard sheet (bottom edge grounded at Z=0.000, center at X=0, Y=0)
    bm = bmesh.new()
    bmesh.ops.create_cube(
        bm, size=1.0,
        matrix=Matrix.Translation((0.0, 0.0, CARDBOARD_H * 0.5)) @
               Matrix.Diagonal((CARDBOARD_W, CARDBOARD_THICK, CARDBOARD_H, 1.0))
    )
    # Angled side wing flaps (classic folded balikbayan box fort silhouette!)
    for sx in (-1.0, 1.0):
        ang = deg(-sx * 36.0)
        flap_w = 0.24
        rot_z = Euler((0.0, 0.0, ang), 'XYZ').to_matrix().to_4x4()
        hinge = Vector((sx * CARDBOARD_W * 0.5, 0.0, CARDBOARD_H * 0.5))
        off = rot_z @ Vector((sx * flap_w * 0.5, 0.0, 0.0))
        bmesh.ops.create_cube(
            bm, size=1.0,
            matrix=Matrix.Translation(hinge + off) @ rot_z @
                   Matrix.Diagonal((flap_w, CARDBOARD_THICK, CARDBOARD_H * 0.96, 1.0))
        )
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me_cb = bpy.data.meshes.new("SM_Prop_BahayCardboard")
    bm.to_mesh(me_cb)
    bm.free()
    me_cb.materials.append(mat_card)
    ob_cb = bpy.data.objects.new("SM_Prop_BahayCardboard", me_cb)
    link_exclusively(ob_cb, col_props)
    ob_cb.parent = root

    # Horizontal packing tape strips + playful crayon marker house roof line
    bm = bmesh.new()
    for z_tape in (CARDBOARD_H * 0.25, CARDBOARD_H * 0.72):
        bmesh.ops.create_cube(
            bm, size=1.0,
            matrix=Matrix.Translation((0.0, 0.0, z_tape)) @
                   Matrix.Diagonal((CARDBOARD_W * 0.98, CARDBOARD_THICK + 3.0 * MM, 44.0 * MM, 1.0))
        )
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me_tp = bpy.data.meshes.new("SM_Prop_BahayTape")
    bm.to_mesh(me_tp)
    bm.free()
    me_tp.materials.append(mat_tape)
    ob_tp = bpy.data.objects.new("SM_Prop_BahayTape", me_tp)
    link_exclusively(ob_tp, col_props)
    ob_tp.parent = root

    # Blue marker "FORT" banner stripe near top edge
    bm = bmesh.new()
    bmesh.ops.create_cube(
        bm, size=1.0,
        matrix=Matrix.Translation((0.0, 0.0, CARDBOARD_H * 0.87)) @
               Matrix.Diagonal((CARDBOARD_W * 0.62, CARDBOARD_THICK + 4.0 * MM, 34.0 * MM, 1.0))
    )
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me_mk = bpy.data.meshes.new("SM_Prop_BahayMarker")
    bm.to_mesh(me_mk)
    bm.free()
    me_mk.materials.append(mat_draw)
    ob_mk = bpy.data.objects.new("SM_Prop_BahayMarker", me_mk)
    link_exclusively(ob_mk, col_props)
    ob_mk.parent = root

    return root


def set_hierarchy_visible(root_obj, visible):
    root_obj.hide_viewport = not visible
    root_obj.hide_render = not visible
    for ch in root_obj.children:
        set_hierarchy_visible(ch, visible)


def place_matchbox_between_hands(mb_root, arm, ground_mode=False):
    pb_l = arm.pose.bones["hand_l"]
    pb_r = arm.pose.bones["hand_r"]
    ml = arm.matrix_world @ pb_l.matrix
    mr = arm.matrix_world @ pb_r.matrix
    pl = ml.translation
    pr = mr.translation
    fl_tip = pl + ml.to_3x3().col[1].normalized() * 0.052
    fr_tip = pr + mr.to_3x3().col[1].normalized() * 0.052
    mid_tip = (fl_tip + fr_tip) * 0.5
    if ground_mode:
        # Placed cleanly flat onto the street RIGHT BETWEEN Paeng's placing fingertips!
        fl_near = pl + ml.to_3x3().col[1].normalized() * 0.036
        fr_near = pr + mr.to_3x3().col[1].normalized() * 0.036
        mid_near = (fl_near + fr_near) * 0.5
        mb_root.location = Vector((mid_near.x, mid_near.y - 0.008, MATCHBOX_H * 0.5 + 0.002))
        mb_root.rotation_euler = Euler((0.0, 0.0, deg(14.0)), 'XYZ')
    else:
        # Cradled cleanly between Paeng's cupped palms, slightly tilted toward viewer!
        mb_root.location = mid_tip + Vector((0.0, -0.006, 0.014))
        mb_root.rotation_euler = Euler((deg(-18.0), deg(6.0), deg(-10.0)), 'XYZ')


def place_tsinelas_in_hand(pivot, arm, side='r'):
    pb = arm.pose.bones[f"hand_{side}"]
    hm = arm.matrix_world @ pb.matrix
    hand_origin = hm.translation
    hand_y = hm.to_3x3().col[1].normalized()

    rest_h = pb.bone.matrix_local.to_3x3().normalized()
    rest_palm_w = Vector((-1.0, 0.0, 0.0)) if side == 'l' else Vector((1.0, 0.0, 0.0))
    palm_loc = rest_h.inverted() @ rest_palm_w
    palm_loc.y = 0.0
    palm_loc.normalize()
    palm_w = (hm.to_3x3() @ palm_loc).normalized()

    # Slipper +Y (toe end) extends cleanly outward along hand_y (fingers gripping heel end!)
    b_y = hand_y
    b_z = palm_w
    b_x = b_y.cross(b_z)
    if b_x.length < 1e-4:
        b_x = Vector((1.0, 0.0, 0.0))
    b_x.normalize()
    b_z = b_x.cross(b_y).normalized()

    grip_pos = hand_origin + hand_y * (PALM_GRIP_OFFSET + 0.012) + palm_w * 0.010
    pivot.matrix_world = Matrix.Translation(grip_pos) @ Matrix((b_x, b_y, b_z)).transposed().to_4x4()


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
    # Bottom-up coordinates: top of image is rows [h - bar_h : h]
    bg = np.array([0.07, 0.09, 0.14, 1.0], dtype=np.float32)
    img_rgba[h - bar_h:h, :, :3] = img_rgba[h - bar_h:h, :, :3] * 0.22 + bg[:3] * 0.78
    img_rgba[h - bar_h:h, :, 3] = 1.0
    # Warm gold accent border at bottom of header bar
    img_rgba[h - bar_h:h - bar_h + 2, :, :3] = np.array([0.96, 0.76, 0.22], dtype=np.float32)

    s = text.upper()
    char_w = 6 * scale
    total_w = len(s) * char_w
    if total_w > w - 16:
        scale = max(1, scale - 1)
        char_w = 6 * scale
    x0 = 12
    y_top = h - 10  # top row of glyph in bottom-up coords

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
    # Crisp 2px dark frame around panel edges
    img_rgba[:2, :, :3] = 0.10
    img_rgba[-2:, :, :3] = 0.10
    img_rgba[:, :2, :3] = 0.10
    img_rgba[:, -2:, :3] = 0.10


def append_oriang_witness(col_target):
    """Append C05_Oriang (tallest skirted girl!) at X = WITNESS_STAGE_X for visual Panel 6 skirt-safe knockback QA."""
    want = {"C05_Oriang_Armature", "C05_Oriang_LOD0", "SM_WaistRope_C05_Oriang_LOD0", "SOCKET_AmmoPouch_R", "SM_Prop_AmmoPouch_LOD0"}
    before = set(bpy.data.objects)
    with bpy.data.libraries.load(ORIANG_BLEND, link=False) as (data_from, data_to):
        data_to.objects = [n for n in data_from.objects if n in want]
    new_objs = [o for o in bpy.data.objects if o not in before]
    for o in new_objs:
        link_exclusively(o, col_target)
        o.hide_viewport = False
        o.hide_render = False
    o_arm = bpy.data.objects["C05_Oriang_Armature"]
    o_mesh = bpy.data.objects["C05_Oriang_LOD0"]
    o_arm.location = Vector((WITNESS_STAGE_X, 0.0, 0.0))
    o_arm.rotation_euler = Euler((0.0, 0.0, 0.0), 'XYZ')
    bpy.context.view_layer.update()
    return o_arm, o_mesh, new_objs


def render_qa_contact_sheet(paeng_arm, paeng_mesh, props_dict, out_png=QA_LOCAL_PNG):
    """Render sunlit 2x3 EEVEE QA contact sheet covering all 6 required hero & target frames."""
    col_stage = get_or_create_collection("COL_Stage_Lighting")
    col_wit   = get_or_create_collection("COL_Witness_Temp")
    ori_arm, ori_mesh, wit_objs = append_oriang_witness(col_wit)

    cam_data = bpy.data.cameras.new("CAM_Paeng_QA")
    cam_data.lens = 52.0
    cam_obj = bpy.data.objects.new("CAM_Paeng_QA", cam_data)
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

    mb_root = props_dict["matchbox"]
    ts_piv  = props_dict["tsinelas"]
    cb_root = props_dict["cardboard"]

    # Bake temporary knockback action onto witness C05_Oriang so depsgraph renders exact f12 pose cleanly!
    ori_bones = sorted(b.name for b in ori_arm.data.bones)
    tmp_wit_act = bake_canonical_action(ori_arm, ori_mesh, "_TMP_WITNESS_KB", 36, eval_target_tumbang_preso_knockback, ori_bones)
    ori_arm.animation_data.action = tmp_wit_act

    # 6 required QA panels: (label, action_name, frame, cam_loc, cam_tgt, mode)
    panels = [
        ("1. Gagamba HoldLoop (f12)",        "AN_C06_Paeng_Gagamba_HoldLoop",  12, ( 0.92, -1.66, 0.72), (0.00, -0.06, 0.48), "gagamba_hold"),
        ("2. Gagamba Squat Place (f16)",     "AN_C06_Paeng_Gagamba_Place",     16, (-1.08, -1.52, 0.54), (0.00, -0.10, 0.34), "gagamba_place"),
        ("3. Tsinelas Aim Hold (f12)",       "AN_C06_Paeng_Tsinelas_HoldLoop", 12, ( 1.05, -1.72, 0.72), (-0.04, -0.02, 0.50), "tsinelas_aim"),
        ("4. Tsinelas Whip Throw (f13)",     "AN_C06_Paeng_Tsinelas_Throw",    13, ( 1.44,  1.42, 0.88), (-0.02, -0.06, 0.47), "tsinelas_throw"),
        ("5. Bahay Fort Shove (f14)",        "AN_C06_Paeng_Bahay_BuildCast",   14, (-1.94, -0.70, 0.76), (0.00, -0.22, 0.47), "bahay_shove"),
        ("6. Target TumbangPreso Knockback (f12)", "AN_C06_Paeng_Target_TumbangPreso_Knockback", 12,
         (WITNESS_STAGE_X + 1.25, -1.72, 0.76), (WITNESS_STAGE_X, 0.06, 0.50), "target_kb"),
    ]

    tmp_dir = tempfile.mkdtemp(prefix="paeng_qa_")
    rendered_arrays = []

    for idx, (label, act_name, frame, cam_loc, cam_tgt, mode) in enumerate(panels):
        set_hierarchy_visible(mb_root, False)
        set_hierarchy_visible(ts_piv, False)
        set_hierarchy_visible(cb_root, False)
        # Never let witness photobomb Paeng panels or vice versa!
        is_target = (mode == "target_kb")
        for o in wit_objs:
            o.hide_viewport = not is_target
            o.hide_render = not is_target
        set_hierarchy_visible(paeng_arm, not is_target)
        # Keep LOD1/LOD2 hidden on Paeng!
        for lod_n in ("C06_Paeng_LOD1", "C06_Paeng_LOD2", "SM_WaistRope_C06_Paeng_LOD1", "SM_WaistRope_C06_Paeng_LOD2", "SM_Prop_AmmoPouch_LOD1", "SM_Prop_AmmoPouch_LOD2"):
            ob_l = bpy.data.objects.get(lod_n)
            if ob_l:
                ob_l.hide_viewport = True
                ob_l.hide_render = True

        if is_target:
            ori_arm.animation_data.action = tmp_wit_act
            sk_w = bpy.data.actions.get("SK__TMP_WITNESS_KB")
            if sk_w and ori_mesh.data.shape_keys and ori_mesh.data.shape_keys.animation_data:
                ori_mesh.data.shape_keys.animation_data.action = sk_w
            sc.frame_set(frame)
            bpy.context.view_layer.update()
            # Show Paeng's spinning Spartan slipper rebounding off shockwave cleanly in front-left of Oriang!
            ts_piv.location = Vector((WITNESS_STAGE_X + 0.14, -0.52, 0.58))
            ts_piv.rotation_euler = Euler((deg(28.0), deg(-35.0), deg(140.0)), 'XYZ')
            set_hierarchy_visible(ts_piv, True)
        else:
            paeng_arm.animation_data.action = bpy.data.actions[act_name]
            sk_act = bpy.data.actions.get(f"SK_{act_name}")
            if sk_act and paeng_mesh.data.shape_keys and paeng_mesh.data.shape_keys.animation_data:
                paeng_mesh.data.shape_keys.animation_data.action = sk_act
            sc.frame_set(frame)
            bpy.context.view_layer.update()

            if mode == "gagamba_hold":
                place_matchbox_between_hands(mb_root, paeng_arm, ground_mode=False)
                set_hierarchy_visible(mb_root, True)
            elif mode == "gagamba_place":
                place_matchbox_between_hands(mb_root, paeng_arm, ground_mode=True)
                set_hierarchy_visible(mb_root, True)
            elif mode == "tsinelas_aim":
                place_tsinelas_in_hand(ts_piv, paeng_arm, side='r')
                set_hierarchy_visible(ts_piv, True)
            elif mode == "tsinelas_throw":
                # f13 is 1 frame after f12 release — flying slipper launched cleanly downrange from right fingertips!
                p_hr = (paeng_arm.matrix_world @ paeng_arm.pose.bones["hand_r"].matrix).translation
                ts_piv.location = p_hr + Vector((-0.06, -0.36, 0.05))
                ts_piv.rotation_euler = Euler((deg(8.0), deg(-14.0), deg(-165.0)), 'XYZ')
                set_hierarchy_visible(ts_piv, True)
            elif mode == "bahay_shove":
                # Place cardboard fort wall cleanly kissing the front of his flat shoving palms (zero clipping!)
                p_hl = (paeng_arm.matrix_world @ paeng_arm.pose.bones["hand_l"].matrix).translation
                p_hr = (paeng_arm.matrix_world @ paeng_arm.pose.bones["hand_r"].matrix).translation
                y_palms = min(p_hl.y, p_hr.y)
                cb_root.location = Vector((0.0, y_palms - 0.010, 0.0))
                cb_root.rotation_euler = Euler((deg(4.0), 0.0, 0.0), 'XYZ')   # subtle +4 deg forward tilt kissing palms!
                set_hierarchy_visible(cb_root, True)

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

    # Restore Paeng visibility cleanly
    set_hierarchy_visible(paeng_arm, True)
    for lod_n in ("C06_Paeng_LOD1", "C06_Paeng_LOD2", "SM_WaistRope_C06_Paeng_LOD1", "SM_WaistRope_C06_Paeng_LOD2", "SM_Prop_AmmoPouch_LOD1", "SM_Prop_AmmoPouch_LOD2"):
        ob_l = bpy.data.objects.get(lod_n)
        if ob_l:
            ob_l.hide_viewport = True
            ob_l.hide_render = True

    # Stitch 2 rows x 3 columns (1920 x 960)
    cols, rows = 3, 2
    sheet = np.zeros((rows * ph, cols * pw, 4), dtype=np.float32)
    for i, a in enumerate(rendered_arrays):
        rr = rows - 1 - (i // cols)   # bottom-up pixel array
        cc = i % cols
        sheet[rr * ph:(rr + 1) * ph, cc * pw:(cc + 1) * pw] = a

    os.makedirs(os.path.dirname(out_png), exist_ok=True)
    im_s = bpy.data.images.new("Paeng_QA_Sheet", cols * pw, rows * ph, alpha=True)
    im_s.pixels.foreach_set(sheet.ravel())
    im_s.filepath_raw = out_png
    im_s.file_format = 'PNG'
    im_s.save()
    bpy.data.images.remove(im_s)
    print(f"[QA SHEET] Rendered 2x3 sunlit EEVEE contact sheet -> {out_png} ({cols*pw}x{rows*ph})")

    # Clean up temporary witness objects & actions so C06_Paeng_AllSkills_Animations.blend stays 100% pure Paeng!
    for act_rm in ("_TMP_WITNESS_KB", "SK__TMP_WITNESS_KB"):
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
    """Verify AN_C06_Paeng_Target_TumbangPreso_Knockback across extreme body & skirt rigs (12-kid portability!)."""
    print("\n--- Cross-Checking Shared Target Knockback Portability (Jopay, Inggo, Oriang, Kikay) ---")
    test_rigs = [
        ("C04_Jopay",  JOPAY_BLEND),   # Shortest legs (useLg=0.357m)
        ("C03_Inggo",  INGGO_BLEND),   # Reference 81-bone canonical rig
        ("C05_Oriang", ORIANG_BLEND),  # Tallest legs (useLg=0.465m) + 25-bone 3-seg skirt + bag
        ("C07_Kikay",  KIKAY_BLEND),   # Tallest shoulders (shZ=0.744m) + 17-bone 2-seg skirt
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


def run(render_qa=True, out_qa_png=QA_LOCAL_PNG):
    print("\n===========================================================================")
    print("  C06_PAENG (DEFENDER — GAGAMBA / TUMBANG PRESO / BAHAY-BAHAYAN) 10-CLIP SUITE")
    print("===========================================================================")

    # 1. Cross-check shared target clip across 4 extreme Youngstar rigs FIRST
    portability_reports = cross_check_shared_target_rigs()

    # 2. Open C06_Paeng.blend cleanly
    bpy.ops.wm.open_mainfile(filepath=PAENG_BLEND)
    bpy.context.scene.render.fps = FPS
    bpy.context.scene.render.fps_base = 1.0

    paeng_arm = bpy.data.objects["C06_Paeng_Armature"]
    paeng_mesh = bpy.data.objects["C06_Paeng_LOD0"]
    paeng_bones = sorted(b.name for b in paeng_arm.data.bones)
    print(f"\n[RIG] C06_Paeng_Armature loaded: {len(paeng_bones)} bones (canonical + pouch_swing)")
    assert len(paeng_bones) == 81, f"Expected 81 bones on C06_Paeng_Armature, got {len(paeng_bones)}"

    # Remove slingshot objects cleanly from skill showcase (leaving canonical armature & waist pouch untouched!)
    for rm_name in ("SM_Prop_Slingshot_LOD0", "SM_Prop_Slingshot_LOD1", "SM_Prop_Slingshot_LOD2", "ARM_Prop_Slingshot", "SOCKET_Slingshot_L"):
        ob = bpy.data.objects.get(rm_name)
        if ob:
            bpy.data.objects.remove(ob, do_unlink=True)

    # Hide LOD1/LOD2 character copies from showcase viewport clutter
    for lod_name in ("C06_Paeng_LOD1", "C06_Paeng_LOD2", "SM_WaistRope_C06_Paeng_LOD1", "SM_WaistRope_C06_Paeng_LOD2", "SM_Prop_AmmoPouch_LOD1", "SM_Prop_AmmoPouch_LOD2"):
        ob = bpy.data.objects.get(lod_name)
        if ob:
            ob.hide_viewport = True
            ob.hide_render = True

    col_props = get_or_create_collection("COL_Props_Paeng")
    props_dict = {
        "matchbox":  build_gagamba_matchbox_and_tingting(col_props),
        "tsinelas":  build_spartan_tsinelas(col_props),
        "cardboard": build_bahay_cardboard_panel(col_props),
    }
    setup_studio_stage_and_lighting()

    # 3. Bake & audit all 9 Paeng Hero Clips + 1 Shared Target Clip onto C06_Paeng_Armature (81 canonical bones!)
    print("\n--- Baking & Auditing 9 C06_Paeng Hero Clips + 1 Shared Target Clip (81 bones) ---")
    qa_reports = []
    for name, n_frames, fn, is_loop, grounded in PAENG_CLIPS + TARGET_CLIPS:
        bake_canonical_action(paeng_arm, paeng_mesh, name, n_frames, fn, paeng_bones)
        qa_reports.append(audit_action(paeng_arm, paeng_mesh, name, n_frames, is_loop, grounded, paeng_bones, fn))

    # 4. Render 2x3 sunlit EEVEE QA contact sheet
    qa_png = None
    if render_qa:
        qa_png = render_qa_contact_sheet(paeng_arm, paeng_mesh, props_dict, out_png=out_qa_png)

    # 5. Leave saved showcase blend cleanly posed at Tsinelas_HoldLoop frame 12 (iconic Tumbang Preso hero silhouette!)
    paeng_arm.animation_data.action = bpy.data.actions["AN_C06_Paeng_Tsinelas_HoldLoop"]
    bpy.context.scene.frame_start = 1
    bpy.context.scene.frame_end = 48
    bpy.context.scene.frame_set(12)
    bpy.context.view_layer.update()

    place_tsinelas_in_hand(props_dict["tsinelas"], paeng_arm, side='r')
    set_hierarchy_visible(props_dict["tsinelas"], True)
    set_hierarchy_visible(props_dict["matchbox"], False)
    set_hierarchy_visible(props_dict["cardboard"], False)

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


def render_from_saved_blend(blend_path=OUT_BLEND, out_qa_png=QA_LOCAL_PNG):
    """Open already-baked C06_Paeng_AllSkills_Animations.blend and render only the 2x3 sunlit EEVEE QA sheet."""
    bpy.ops.wm.open_mainfile(filepath=blend_path)
    paeng_arm  = bpy.data.objects["C06_Paeng_Armature"]
    paeng_mesh = bpy.data.objects["C06_Paeng_LOD0"]
    props_dict = {
        "matchbox":  bpy.data.objects["PROP_Gagamba_Root"],
        "tsinelas":  bpy.data.objects["PROP_Tsinelas_Pivot"],
        "cardboard": bpy.data.objects["PROP_BahayCardboard_Root"],
    }
    return render_qa_contact_sheet(paeng_arm, paeng_mesh, props_dict, out_png=out_qa_png)


if __name__ == "__main__":
    import sys
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out_qa = QA_LOCAL_PNG
    if "--out-qa" in argv:
        out_qa = argv[argv.index("--out-qa") + 1]
    if "--render-only" in argv:
        render_from_saved_blend(OUT_BLEND, out_qa_png=out_qa)
    elif "--bake-only" in argv:
        run(render_qa=False, out_qa_png=out_qa)
    else:
        run(render_qa=True, out_qa_png=out_qa)
