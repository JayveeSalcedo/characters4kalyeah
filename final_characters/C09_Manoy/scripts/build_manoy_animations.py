"""
Hero #6: C09_Manoy (Seeker — Taya Wind-Up Racer / You're It Buff / Kariling Tire Roll) — Complete 8-Clip Game-Ready Animation Suite
Blender 5.3.0 | 30 fps | Canonical 81-Bone + Skirt/Pouch-Safe Auto-IK Engine | ZERO .scale fcurves | Rest-Roll-Agnostic Auto-IK

Clips baked onto C09_Manoy_Armature (81 canonical bones incl. `pouch_swing`, 0.988 m tall,
saved in C09_Manoy_AllSkills_Animations.blend):
  Skill 1 — Taya Wind-Up Racer (Retro Wind-Up Toy Car):
    1. AN_C09_Manoy_Racer_Equip              (1..24) : Holds wind-up toy racer in left palm, gives brass key 2 crisp clicking crank twists, eager grin
    2. AN_C09_Manoy_Racer_HoldLoop           (1..48) : Seamless sprightly racer's ready crouch holding buzzing car low near right hip/chest w/ rev wobble
    3. AN_C09_Manoy_Racer_Launch             (1..30) : Athletic track-starter crouch, plants racer flat & quick forward flick-release (~Z=0.10m), pumped fist, springs up
  Skill 2 — You're It! Buff Cast (Instant Expressive Tag-Pip Buff):
    4. AN_C09_Manoy_TayaBuff_Cast            (1..28) : Pumps left slingshot hand & slaps right palm onto fork (charging 3 tag pips), double-jab "TAG — YOU'RE IT!" point
  Skill 3 — Kariling Tire Roll (Rubber Bicycle Tire + Bamboo Pusher Stick):
    5. AN_C09_Manoy_Kariling_Equip           (1..24) : Sets upright rubber tire beside right hip, left hand steadies top rim, right hand tucks bamboo stick behind tread
    6. AN_C09_Manoy_Kariling_HoldLoop        (1..48) : Seamless Filipino Kariling street-race starting stance leaning eagerly on balls of feet
    7. AN_C09_Manoy_Kariling_PushCast        (1..32) : Coils back, lunges forward hard onto left foot driving bamboo pusher stick forcefully forward launching tire

  Shared Target Clip (proportion-adaptive across ALL 12 canonical Youngstars, 2-seg & 3-seg skirt + pouch_swing safe!):
    8. AN_C09_Manoy_Target_Kariling_Knockdown (1..34): Non-loop (1.13s) — swept off feet by rolling Kariling tire -> feet kick up, seated butt-flop sprawl (hands braced on street, dizzy head-shake), brisk scramble-up to grounded flat soles!

Exporter & Reusable Engine API:
  Exposes `get_manoy_action_evaluators()`, `get_shared_target_evaluators()`, `eval_target_kariling_knockdown`,
  `bake_canonical_action`, `solve_limb_ik` (`solve_2bone_ik_auto`), `aim_bone_world` (`aim_bone_world_y`),
  `ground_feet_flat`, `zero_scale_fcurves` (`strip_scale_fcurves`), `apply_kid_pose`, `MANOY_CLIPS`, and `TARGET_CLIPS`
  matching `build_kikay_animations.py` so Unity exporters can import and bake natively onto ALL 12 Youngstars.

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
MANOY_BLEND  = os.path.join(CHARS_ROOT, "C09_Manoy",  "C09_Manoy.blend")
PAENG_BLEND  = os.path.join(CHARS_ROOT, "C06_Paeng",  "C06_Paeng.blend")
ORIANG_BLEND = os.path.join(CHARS_ROOT, "C05_Oriang", "C05_Oriang.blend")
JOPAY_BLEND  = os.path.join(CHARS_ROOT, "C04_Jopay",  "C04_Jopay.blend")
KIKAY_BLEND  = os.path.join(CHARS_ROOT, "C07_Kikay",  "C07_Kikay.blend")
OUT_BLEND    = os.path.join(CHARS_ROOT, "C09_Manoy",  "C09_Manoy_AllSkills_Animations.blend")
QA_LOCAL_PNG = os.path.join(CHARS_ROOT, "C09_Manoy",  "manoy_animations_qa.png")
QA_BRAIN_PNG = "/Users/virgiliosalcedo/.gemini/antigravity/brain/1c81d245-8a3b-4b48-b73e-57ee6e51b159/manoy_animations_qa.png"

WITNESS_STAGE_X = 2.40   # Witness target C05_Oriang X position in showcase stage

# Reference rig proportions (C03_Inggo) for proportion-adaptive shared target clip across all 12 kids
REF_PEL_Z     = 0.4666
REF_SH_Z      = 0.6735
REF_FT_Z      = 0.0566
REF_USABLE_LG = REF_PEL_Z - REF_FT_Z   # 0.4100 m
REF_ARM_LEN   = 0.2463

# Calibrated Manoy prop dimensions (1 Blender unit = 1 metre)
RACER_LEN           = 136.0 * MM
RACER_WID           =  76.0 * MM
RACER_HGT           =  54.0 * MM
RACER_WHEEL_RAD     =  16.0 * MM
KARILING_TIRE_DIA   = 420.0 * MM   # 0.42 m diameter rubber bicycle tire (top rim Z=0.42 m!)
KARILING_TIRE_RAD   = KARILING_TIRE_DIA * 0.5
KARILING_TIRE_TUBE  =  26.0 * MM
KARILING_STICK_LEN  = 410.0 * MM   # Tail -0.13m to tip +0.28m (+fork to +0.32m) -> hugs outer rear tread cleanly!
KARILING_STICK_TIP  = 315.0 * MM   # Distance from right hand grip to forked bamboo guide V-tip
KARILING_STICK_RAD  =  10.5 * MM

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
# Reused directly from build_kikay_animations.py + seated floor-aware skirt pooling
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
    if grip_style == 'racer_cradle':
        # Gentle cupped palm cradling Manoy's wind-up toy racer cleanly!
        per_finger = [0.34, 0.38, 0.40, 0.36]
        splay_mult = 0.28
    elif grip_style == 'key_twist':
        # Crisp thumb-and-index pinch cranking the brass wind-up T-key!
        per_finger = [0.68, 0.78, 0.84, 0.86]
        splay_mult = 0.20
    elif grip_style == 'point_youre_it':
        # UNMISTAKABLE playful "TAG — YOU'RE IT!" razor-sharp extended index finger jab!
        per_finger = [-0.07, 1.02, 1.06, 1.02]
        splay_mult = 0.08
    elif grip_style == 'slingshot_hold':
        # Firm athletic grip around Manoy's slingshot handle!
        per_finger = [0.78, 0.84, 0.86, 0.82]
        splay_mult = 0.14
    elif grip_style == 'slap_palm':
        # Crisp flat open palm slapping onto the slingshot fork to charge 3 tag pips!
        per_finger = [0.06, 0.08, 0.10, 0.10]
        splay_mult = 0.42
    elif grip_style == 'tire_steady':
        # Cupped fingers steadying the top rubber tread of the Kariling tire!
        per_finger = [0.38, 0.42, 0.44, 0.38]
        splay_mult = 0.48
    elif grip_style == 'stick_grip':
        # Tight sprinter grip wrapping around the bamboo Kariling pusher stick!
        per_finger = [0.84, 0.88, 0.90, 0.86]
        splay_mult = 0.12
    elif grip_style == 'pump_fist':
        # Energetic triumphant street-racer victory fist!
        per_finger = [0.92, 0.96, 0.96, 0.92]
        splay_mult = 0.10
    elif grip_style == 'brace_flat':
        # Braced open palm planting safely on the concrete during seated knockdown!
        per_finger = [0.08, 0.10, 0.12, 0.12]
        splay_mult = 0.68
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

    if grip_style == 'key_twist':
        thumb_spec = [("01", sign * 36.0, -sign * 26.0), ("02", sign * 32.0, 0.0), ("03", sign * 20.0, 0.0)]
    elif grip_style == 'point_youre_it':
        # Thumb tucked crisply over curled middle finger so extended index finger reads razor-sharp!
        thumb_spec = [("01", sign * 48.0, sign * 10.0), ("02", sign * 52.0, 0.0), ("03", sign * 42.0, 0.0)]
    elif grip_style in ('stick_grip', 'slingshot_hold', 'pump_fist'):
        thumb_spec = [("01", sign * 40.0, -sign * 26.0), ("02", sign * 38.0, 0.0), ("03", sign * 28.0, 0.0)]
    elif grip_style in ('racer_cradle', 'tire_steady'):
        thumb_spec = [("01", sign * 18.0, -sign * 16.0), ("02", sign * 14.0, 0.0), ("03", sign * 10.0, 0.0)]
    elif grip_style in ('slap_palm', 'brace_flat', 'open'):
        thumb_spec = [("01", sign * 8.0, -sign * 12.0), ("02", sign * 6.0, 0.0), ("03", sign * 4.0, 0.0)]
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
    plus upgraded leg-clearance-safe & FLOOR-AWARE SEATED-POOLING layered skirt drape on ALL skirted girls
    (C07_Kikay 2-seg pleated mini skirt, C05_Oriang 3-seg tiered skirt, C01_Narda).
    Guarantees ZERO thigh/knee clipping AND ZERO floor sinking even during seated butt-flop knockdowns!
    """
    pb_root = arm.pose.bones.get("skirt_root")
    fr_flare_deg = 0.0
    if pb_root is not None:
        has_03 = arm.pose.bones.get("skirt_f_03") is not None
        has_04 = arm.pose.bones.get("skirt_f_04") is not None
        yaw_q = Quaternion(Vector((0.0, 0.0, 1.0)), deg(pelvis_yaw))
        fwd_w = (yaw_q @ Vector((0.0, -1.0, 0.0))).normalized()
        up_z = Vector((0.0, 0.0, 1.0))

        # Measure how far each thigh swings forward (-Y) or backward (+Y) relative to vertical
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

        # Check if character is seated/low on the street (pel_w.z low!)
        pel_w = arm.matrix_world @ arm.pose.bones["pelvis"].head
        pel_rest_z = arm.data.bones["pelvis"].head_local.z
        crouch_drop = max(0.0, pel_rest_z - pel_w.z)
        seat_start_z = 0.42 if has_04 else 0.30
        seated_w = clamp((seat_start_z - pel_w.z) / 0.14, 0.0, 1.0)

        # When seated reclined backward (pelvis_pitch > 0), pelvis itself tilts front UP and back DOWN!
        # Counter-rotating skirt_root back toward horizontal (POSITIVE root_pitch_x!) lifts the back waistband
        # cleanly UP off the asphalt so back skirt tiers pool smoothly on the street instead of sinking below Z=0!
        root_lift_deg = 0.0 if has_03 else clamp((max_fwd_thigh - 10.0) * 0.48 * (1.0 - seated_w), 0.0, 21.0)
        asym_fwd = thigh_fwd_ang['l'] - thigh_fwd_ang['r']
        root_roll_help = 0.0 if has_03 else clamp(asym_fwd * 0.12, -5.5, 5.5)

        if pelvis_pitch > 0.0 and seated_w > 0.05:
            # Reclined seated butt-flop: counter-rotate pelvis_pitch so skirt_root stays level (and slightly back-lifted)!
            root_pitch_x = clamp(pelvis_pitch * lerp(0.85, 1.05, seated_w) - root_lift_deg, -34.0, 32.0)
        else:
            root_pitch_x = clamp(pelvis_pitch * 0.85 - root_lift_deg, -34.0, 16.0)
        root_roll_y  = clamp(-pelvis_roll * (0.45 if has_03 else 0.68) + root_roll_help, -13.0, 13.0)
        q_grav = Quaternion(Vector((1.0, 0.0, 0.0)), deg(root_pitch_x)) @ \
                 Quaternion(Vector((0.0, 1.0, 0.0)), deg(root_roll_y))
        apply_bone_world_delta_rot(arm, pb_root, q_grav)
        bpy.context.view_layer.update()

        crouch_front_extra = clamp(crouch_drop * (115.0 if has_03 else 132.0), 0.0, 22.0)

        r_pad = 0.008 if has_03 else 0.016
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
            elif seated_w > 0.05:
                # 3-seg & 4-seg skirts seated over outstretched thighs: smooth front drape ON TOP + clean outward pool!
                if cname in ("f", "fl", "fr"):
                    direct_front_clear = seated_w * (96.0 if has_04 else 82.0)
                elif cname in ("l", "r"):
                    direct_front_clear = seated_w * (96.0 if has_04 else 72.0)
                else:
                    direct_front_clear = seated_w * (102.0 if has_04 else 72.0)

            front_bias = crouch_front_extra if cname in ("f", "fl", "fr") else (crouch_front_extra * 0.42)
            # Distribute total flare across segments (<=39 deg/seg) so skirt pools smoothly onto street!
            if has_04:
                max_tot = 128.0 if seated_w > 0.15 else 60.0
            elif has_03:
                max_tot = 102.0 if seated_w > 0.15 else 56.0
            else:
                max_tot = 66.0 if seated_w > 0.25 else 51.0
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

        # Floor guard heights per segment (keeps hem vertices strictly above Z=0.000m when sitting on asphalt!)
        if has_04:
            floor_guard_z = {"01": 0.105, "02": 0.085, "03": 0.072, "04": 0.062}
        elif has_03:
            floor_guard_z = {"01": 0.088, "02": 0.064, "03": 0.056}
        else:
            floor_guard_z = {"01": 0.055, "02": 0.036}

        for idx, (cname, rad_rest) in enumerate(SKIRT_CHAINS):
            flare_dir = chain_push_dirs[idx]
            flare_ax = flare_dir.cross(up_z).normalized()
            flare_tot = smooth_flares[idx]
            theta = idx * (2.0 * math.pi / 8.0)
            hem_ripple = skirt_wave_amp * 0.65 * math.sin(skirt_wave_phase + theta - 0.9)

            if has_04:
                if seated_w > 0.15:
                    seg_specs = [
                        ("01", flare_tot * 0.30, skirt_swish_yaw * 0.20, wind_mag * 0.25),
                        ("02", flare_tot * 0.28 + hem_ripple * 0.25, skirt_swish_yaw * 0.30, wind_mag * 0.30),
                        ("03", flare_tot * 0.24 + hem_ripple * 0.35, skirt_swish_yaw * 0.25, wind_mag * 0.25),
                        ("04", flare_tot * 0.18 + hem_ripple * 0.40, skirt_swish_yaw * 0.25, wind_mag * 0.20),
                    ]
                else:
                    seg_specs = [
                        ("01", flare_tot * 0.58, skirt_swish_yaw * 0.20, wind_mag * 0.25),
                        ("02", flare_tot * 0.20 + hem_ripple * 0.30, skirt_swish_yaw * 0.30, wind_mag * 0.30),
                        ("03", flare_tot * 0.12 + hem_ripple * 0.40, skirt_swish_yaw * 0.25, wind_mag * 0.25),
                        ("04", flare_tot * 0.10 + hem_ripple * 0.50, skirt_swish_yaw * 0.25, wind_mag * 0.20),
                    ]
            elif has_03:
                if seated_w > 0.15:
                    # Distribute evenly across all 3 tiers when pooling on street so no single bone exceeds 39 deg!
                    seg_specs = [
                        ("01", flare_tot * 0.37, skirt_swish_yaw * 0.25, wind_mag * 0.30),
                        ("02", flare_tot * 0.35 + hem_ripple * 0.35, skirt_swish_yaw * 0.40, wind_mag * 0.40),
                        ("03", flare_tot * 0.28 + hem_ripple * 0.50, skirt_swish_yaw * 0.35, wind_mag * 0.30),
                    ]
                else:
                    seg_specs = [
                        ("01", flare_tot * 0.72, skirt_swish_yaw * 0.25, wind_mag * 0.30),
                        ("02", flare_tot * 0.18 + hem_ripple * 0.40, skirt_swish_yaw * 0.40, wind_mag * 0.40),
                        ("03", flare_tot * 0.10 + hem_ripple * 0.60, skirt_swish_yaw * 0.35, wind_mag * 0.30),
                    ]
            else:
                if seated_w > 0.25:
                    seg_specs = [
                        ("01", flare_tot * 0.58, skirt_swish_yaw * 0.35, wind_mag * 0.40),
                        ("02", flare_tot * 0.42 + hem_ripple * 0.45, skirt_swish_yaw * 0.65, wind_mag * 0.60),
                    ]
                else:
                    seg_specs = [
                        ("01", flare_tot * 0.84, skirt_swish_yaw * 0.35, wind_mag * 0.40),
                        ("02", flare_tot * 0.16 + hem_ripple * 0.55, skirt_swish_yaw * 0.65, wind_mag * 0.60),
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

                # Floor-aware pooling lift: if this segment's tail still dips below floor_guard_z,
                # flare it smoothly outward up to 39 deg max so the hem spreads across the pavement!
                if seated_w > 0.05:
                    g_z = floor_guard_z.get(seg, 0.032)
                    p_hd = arm.matrix_world @ pb.head
                    p_tl = arm.matrix_world @ pb.tail
                    if p_tl.z < g_z and p_hd.z > p_tl.z - 0.02:
                        seg_len = max(0.03, (p_tl - p_hd).length)
                        cur_dz = clamp((p_hd.z - p_tl.z) / seg_len, -0.98, 0.98)
                        want_dz = clamp((p_hd.z - g_z) / seg_len, -0.98, 0.98)
                        extra_deg = math.degrees(math.asin(cur_dz) - math.asin(want_dz))
                        if extra_deg > 0.5:
                            use_f2 = clamp(use_f + extra_deg * 1.08, -4.0, 39.0)
                            q_fl2 = Quaternion(flare_ax, deg(use_f2))
                            apply_bone_world_delta_rot(arm, pb, q_sw @ q_wd @ q_fl2)
                            bpy.context.view_layer.update()

    # 2. Canonical waist ammo pouch (`pouch_swing` on front-right hip, X < 0, Y < 0)
    pb_pouch = arm.pose.bones.get("pouch_swing")
    if pb_pouch is not None:
        skirt_pouch_clear = max(0.0, (fr_flare_deg - 10.0) * 0.55)
        grav_x = clamp(pelvis_pitch * 0.55 + pouch_back_deg - skirt_pouch_clear * 0.35, -55.0, 22.0)
        out_y  = clamp(-pelvis_roll * 0.40 + pouch_out_deg + skirt_pouch_clear * 0.65, -10.0, 38.0)
        q_pouch = Quaternion(Vector((0.0, 1.0, 0.0)), deg(out_y)) @ Quaternion(Vector((1.0, 0.0, 0.0)), deg(grav_x))
        apply_bone_world_delta_rot(arm, pb_pouch, q_pouch)

    # 3. Optional hip bag (Oriang portability — lifts gently outward when seated so bag clears pavement!)
    pb_b1 = arm.pose.bones.get("bag_01")
    pb_b2 = arm.pose.bones.get("bag_02")
    if pb_b1 is not None:
        pel_z_now = (arm.matrix_world @ arm.pose.bones["pelvis"].head).z
        seat_bag = clamp((0.28 - pel_z_now) / 0.12, 0.0, 1.0)
        bag_out = clamp(pouch_out_deg + seat_bag * 22.0, -14.0, 34.0)
        bag_bk  = clamp(pouch_back_deg - seat_bag * 12.0, -24.0, 14.0)
        q_b1 = Quaternion(Vector((0.0, 1.0, 0.0)), deg(bag_out)) @ Quaternion(Vector((1.0, 0.0, 0.0)), deg(bag_bk))
        apply_bone_world_delta_rot(arm, pb_b1, q_b1)
    if pb_b2 is not None:
        bpy.context.view_layer.update()
        pel_z_now = (arm.matrix_world @ arm.pose.bones["pelvis"].head).z
        seat_bag = clamp((0.28 - pel_z_now) / 0.12, 0.0, 1.0)
        q_b2 = Quaternion(Vector((0.0, 1.0, 0.0)), deg(clamp(pouch_out_deg * 0.45 + seat_bag * 14.0, -8.0, 24.0))) @ \
               Quaternion(Vector((1.0, 0.0, 0.0)), deg(clamp(pouch_back_deg * 0.45, -8.0, 8.0)))
        apply_bone_world_delta_rot(arm, pb_b2, q_b2)


    # 4. Optional back cape (`cape_root` + 5x4 chains on C08_Karding) — pools smoothly across concrete when seated!
    if arm.pose.bones.get("cape_root") is not None:
        pel_z_now = (arm.matrix_world @ arm.pose.bones["pelvis"].head).z
        seat_cape = clamp((0.43 - pel_z_now) / 0.14, 0.0, 1.0)
        if seat_cape > 0.02:
            yaw_q_c = Quaternion(Vector((0.0, 0.0, 1.0)), deg(pelvis_yaw))
            up_z_c = Vector((0.0, 0.0, 1.0))
            cape_chains = [
                ("cape_c",       Vector(( 0.00, 1.00, 0.0))),
                ("cape_mid_l",   Vector(( 0.34, 0.94, 0.0))),
                ("cape_mid_r",   Vector((-0.34, 0.94, 0.0))),
                ("cape_outer_l", Vector(( 0.64, 0.77, 0.0))),
                ("cape_outer_r", Vector((-0.64, 0.77, 0.0))),
            ]
            cape_guard = {"01": 0.155, "02": 0.125, "03": 0.098, "04": 0.078}
            for cname, cdir in cape_chains:
                out_w = (yaw_q_c @ cdir).normalized()
                c_ax = out_w.cross(up_z_c).normalized()
                for seg, base_f in (("01", 32.0), ("02", 28.0), ("03", 24.0), ("04", 18.0)):
                    pb_c = arm.pose.bones.get(f"{cname}_{seg}")
                    if pb_c is None:
                        continue
                    use_c = clamp(base_f * seat_cape, 0.0, 38.0)
                    apply_bone_world_delta_rot(arm, pb_c, Quaternion(c_ax, deg(use_c)))
                    bpy.context.view_layer.update()
                    p_hd = arm.matrix_world @ pb_c.head
                    p_tl = arm.matrix_world @ pb_c.tail
                    gz = cape_guard[seg]
                    if p_tl.z < gz and p_hd.z > p_tl.z - 0.02:
                        slen = max(0.03, (p_tl - p_hd).length)
                        cur_dz = clamp((p_hd.z - p_tl.z) / slen, -0.98, 0.98)
                        want_dz = clamp((p_hd.z - gz) / slen, -0.98, 0.98)
                        extra = math.degrees(math.asin(cur_dz) - math.asin(want_dz))
                        if extra > 0.5:
                            apply_bone_world_delta_rot(arm, pb_c, Quaternion(c_ax, deg(clamp(use_c + extra * 1.15, 0.0, 42.0))))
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
    seat_z_target=None, seat_z_blend=0.0,
    pelvis_pitch=0.0, pelvis_roll=0.0, pelvis_yaw=0.0,
    spine_pitch=0.0, spine_roll=0.0, spine_yaw=0.0,
    head_pitch=0.0, head_roll=0.0, head_yaw=0.0,
    clav_lift_l=0.0, clav_lift_r=0.0,
    clav_fwd_l=0.0, clav_fwd_r=0.0,
    foot_l_xy=( 0.118, -0.052), foot_r_xy=(-0.118,  0.048),
    foot_l_z=0.0, foot_r_z=0.0,
    foot_l_pitch=0.0, foot_r_pitch=0.0,
    foot_l_yaw=0.0, foot_r_yaw=0.0,
    ball_l_flat=False, ball_r_flat=False,
    knee_l_bias=Vector(( 0.15, -0.38, -0.08)),
    knee_r_bias=Vector((-0.15, -0.38, -0.08)),
    hand_l_tgt=Vector(( 0.21, -0.12, 0.56)),
    hand_r_tgt=Vector((-0.21, -0.12, 0.56)),
    hand_ground_l=0.0, hand_ground_r=0.0,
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
    Supports optional `seat_z_target`/`seat_z_blend` and `hand_ground_l/r` so seated knockdowns
    anchor butt and bracing hands solidly ON the street (Z >= 0.000 m) across every body proportion!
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

    # Optional seated world-Z anchor: guarantees butt sits solidly ON concrete across all 12 kids!
    if seat_z_target is not None and seat_z_blend > 1e-4:
        # Skirted 3-seg girls (Oriang/Narda) get a tiny +10mm cushion so layered tiers drape cleanly over seat!
        skirt_cushion = 0.012 if ("skirt_f_03" in bones) else 0.0
        want_seat_dz = (seat_z_target + skirt_cushion) - pel_rest_z
        eff_pelvis_dz = lerp(eff_pelvis_dz, want_seat_dz, clamp(seat_z_blend))
        if proportional:
            hand_z_shift = (sh_rest_z - REF_SH_Z) + (eff_pelvis_dz - pelvis_dz)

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

    # Arms & Hands (supports floor-relative bracing hands via hand_ground_l/r!)
    bpy.context.view_layer.update()
    sh_l = arm.matrix_world @ arm.pose.bones["upperarm_l"].head
    sh_r = arm.matrix_world @ arm.pose.bones["upperarm_r"].head

    hl_z = lerp(hand_l_tgt.z + tot_hand_z_sh, hand_l_tgt.z + air_lift_z, clamp(hand_ground_l))
    hr_z = lerp(hand_r_tgt.z + tot_hand_z_sh, hand_r_tgt.z + air_lift_z, clamp(hand_ground_r))
    hl = Vector((hand_l_tgt.x * hand_xy_scale, hand_l_tgt.y * hand_xy_scale + base_y, hl_z))
    hr = Vector((hand_r_tgt.x * hand_xy_scale, hand_r_tgt.y * hand_xy_scale + base_y, hr_z))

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
# BASE READY STANCES
# C09_Manoy measured proportions: pelZ=0.5056, footZ=0.0605, shZ=0.7125, armL=0.2686, legL=0.4047
# ---------------------------------------------------------------------------
def eval_manoy_ready(u=0.0):
    """Energetic, fast-footed Filipino street racer & champion Habulan/Taya chaser ready stance."""
    w = u * 2.0 * math.pi
    b = math.sin(w)
    return dict(
        pelvis_dx=0.0, pelvis_dy=0.0, pelvis_dz=-0.032 + 0.008 * b,
        pelvis_pitch=-6.0, pelvis_roll=0.0, pelvis_yaw=-5.0,
        spine_pitch=-5.0, spine_roll=0.0, spine_yaw=5.0,
        head_pitch=8.0, head_roll=-2.0, head_yaw=2.0,
        clav_lift_l=5.0, clav_lift_r=5.0,
        clav_fwd_l=5.0, clav_fwd_r=5.0,
        foot_l_xy=( 0.122, -0.062), foot_r_xy=(-0.122,  0.052),
        foot_l_z=0.0, foot_r_z=0.0,
        foot_l_pitch=0.0, foot_r_pitch=0.0,
        foot_l_yaw=10.0, foot_r_yaw=-14.0,
        ball_l_flat=False, ball_r_flat=False,
        knee_l_bias=Vector(( 0.16, -0.38, -0.08)),
        knee_r_bias=Vector((-0.16, -0.38, -0.08)),
        hand_l_tgt=Vector(( 0.205, -0.115, 0.545 + 0.008 * b)),
        hand_r_tgt=Vector((-0.205, -0.115, 0.545 + 0.008 * b)),
        elbow_l_off=Vector(( 0.24,  0.18, -0.12)),
        elbow_r_off=Vector((-0.24,  0.18, -0.12)),
        hand_aim_l=Vector(( 0.14, -0.72, -0.68)),
        hand_aim_r=Vector((-0.14, -0.72, -0.68)),
        palm_l=Vector((-0.88, -0.24, -0.22)),
        palm_r=Vector(( 0.88, -0.24, -0.22)),
        hand_curl_l=0.45, hand_curl_r=0.45,
        hand_spread_l=0.28, hand_spread_r=0.28,
        grip_l='default', grip_r='default',
        pouch_out_deg=5.0, pouch_back_deg=1.0,
        skirt_billow=8.0,
    )


def eval_shared_ready(u=0.0):
    """Proportion-adaptive neutral street ready stance for ALL 12 canonical Youngstars."""
    w = u * 2.0 * math.pi
    b = math.sin(w)
    return dict(
        proportional=True,
        pelvis_dx=0.0, pelvis_dy=0.0, pelvis_dz=-0.028 + 0.006 * b,
        pelvis_pitch=-4.0, pelvis_roll=0.0, pelvis_yaw=0.0,
        spine_pitch=-4.0, spine_roll=0.0, spine_yaw=0.0,
        head_pitch=6.0, head_roll=0.0, head_yaw=0.0,
        clav_lift_l=4.0, clav_lift_r=4.0,
        clav_fwd_l=4.0, clav_fwd_r=4.0,
        foot_l_xy=( 0.118, -0.045), foot_r_xy=(-0.118,  0.045),
        foot_l_z=0.0, foot_r_z=0.0,
        foot_l_pitch=0.0, foot_r_pitch=0.0,
        foot_l_yaw=10.0, foot_r_yaw=-12.0,
        ball_l_flat=False, ball_r_flat=False,
        knee_l_bias=Vector(( 0.15, -0.38, -0.08)),
        knee_r_bias=Vector((-0.15, -0.38, -0.08)),
        hand_l_tgt=Vector(( 0.205, -0.105, 0.515 + 0.006 * b)),
        hand_r_tgt=Vector((-0.205, -0.105, 0.515 + 0.006 * b)),
        elbow_l_off=Vector(( 0.24,  0.18, -0.12)),
        elbow_r_off=Vector((-0.24,  0.18, -0.12)),
        hand_aim_l=Vector(( 0.14, -0.70, -0.70)),
        hand_aim_r=Vector((-0.14, -0.70, -0.70)),
        palm_l=Vector((-0.88, -0.22, -0.22)),
        palm_r=Vector(( 0.88, -0.22, -0.22)),
        hand_curl_l=0.38, hand_curl_r=0.38,
        hand_spread_l=0.30, hand_spread_r=0.30,
        grip_l='default', grip_r='default',
        pouch_out_deg=5.0, pouch_back_deg=1.0,
        skirt_billow=8.0,
        seat_z_target=None, seat_z_blend=0.0,
        hand_ground_l=0.0, hand_ground_r=0.0,
    )


# ===========================================================================
# SKILL 1 — TAYA WIND-UP RACER (Equip 24f, HoldLoop 48f, Launch 30f)
# Energetic street racer winding his brass-key toy car & track-starter flick launch!
# ===========================================================================
def eval_racer_hold_loop(u):
    """
    2. AN_C09_Manoy_Racer_HoldLoop (1..48, SEAMLESS LOOP f1 == f48!):
    Sprightly racer's ready crouch holding his buzzing wind-up toy car low near right hip/chest
    with both hands cupped cleanly around it (subtle bouncy shoulder rev-up wobble while aiming!).
    """
    w  = u * 2.0 * math.pi
    s1 = math.sin(w)
    c1 = math.cos(w)
    s2 = math.sin(2.0 * w)
    c2 = math.cos(2.0 * w)
    buzz = math.sin(4.0 * w)        # subtle buzzing wind-up spring vibration!
    bounce = 0.5 - 0.5 * c2

    return dict(
        pelvis_dx=-0.012 + 0.010 * s1,
        pelvis_dy=-0.008 + 0.006 * c1,
        pelvis_dz=-0.088 + 0.016 * c2,
        pelvis_pitch=-14.0 - 2.0 * bounce,
        pelvis_roll=3.0 + 2.5 * s1,
        pelvis_yaw=-10.0 + 4.0 * s1,
        spine_pitch=-12.0 - 2.0 * bounce,
        spine_roll=-3.0 - 2.0 * s1,
        spine_yaw=8.0 - 3.5 * s1,
        head_pitch=22.0 + 2.0 * bounce,             # eyes locked keenly down the launch lane!
        head_roll=-5.0 - 3.0 * s1,
        head_yaw=4.0 + 6.0 * s1,
        clav_lift_l=8.0 + 3.0 * bounce,
        clav_lift_r=10.0 + 3.5 * bounce,
        clav_fwd_l=18.0 + 2.0 * c2,
        clav_fwd_r=14.0 + 2.5 * c2,
        foot_l_xy=( 0.136, -0.086),
        foot_r_xy=(-0.136,  0.072),
        foot_l_z=0.0, foot_r_z=0.0,
        foot_l_pitch=0.0, foot_r_pitch=0.0,
        foot_l_yaw=12.0, foot_r_yaw=-18.0,
        ball_l_flat=False, ball_r_flat=False,
        knee_l_bias=Vector(( 0.18, -0.40, -0.05)),
        knee_r_bias=Vector((-0.18, -0.40, -0.05)),
        # Both hands cupped low near right-front hip/chest holding the buzzing wind-up racer!
        hand_l_tgt=Vector(( 0.020 + 0.006 * s1 + 0.003 * buzz, -0.228 - 0.008 * c1, 0.515 + 0.014 * c2 + 0.004 * buzz)),
        elbow_l_off=Vector(( 0.25,  0.10, -0.14)),
        hand_aim_l=Vector((-0.34, -0.92, -0.18)),
        palm_l=Vector((-0.82, -0.16,  0.54)),       # cupped left palm cradling chassis from underneath/left
        hand_curl_l=0.38, hand_spread_l=0.28, grip_l='racer_cradle',
        hand_r_tgt=Vector((-0.118 + 0.006 * s1 - 0.003 * buzz, -0.220 - 0.008 * c1, 0.528 + 0.014 * c2 - 0.004 * buzz)),
        elbow_r_off=Vector((-0.26,  0.12, -0.12)),
        hand_aim_r=Vector(( 0.26, -0.94, -0.20)),
        palm_r=Vector(( 0.84, -0.18, -0.50)),       # right hand cupped atop/behind racer ready to drop!
        hand_curl_r=0.42, hand_spread_r=0.28, grip_r='racer_cradle',
        blink_l=0.0, blink_r=0.0,
        pouch_out_deg=9.0 + 2.5 * bounce, pouch_back_deg=3.0 * c2,
    )


def eval_racer_equip(u):
    """
    1. AN_C09_Manoy_Racer_Equip (1..24, non-loop):
      f1..f8   : Holds his wind-up toy racer up cleanly in his cupped left palm in front of chest
      f9..f20  : Gives the brass wind-up key 2 CRISP CLICKING CRANK TWISTS with his right fingers!
      f21..f24 : Eager wide grin ready to race, settling cleanly into Racer_HoldLoop!
    (QA PANEL 1 at f14 -> u = 13/23 ~ 0.5652 -> right at crisp crank twist peak!)
    """
    ready = eval_manoy_ready(0.0)
    hold0 = eval_racer_hold_loop(0.0)

    # Base wind-up display pose: toy racer cradled boldly in left palm, angled 3/4 so camera sees car + brass key!
    crank_base = dict(
        pelvis_dx=0.012, pelvis_dy=-0.004, pelvis_dz=-0.052,
        pelvis_pitch=-9.0, pelvis_roll=-3.0, pelvis_yaw=10.0,
        spine_pitch=-8.0, spine_roll=3.5, spine_yaw=-6.0,
        head_pitch=-8.0, head_roll=-7.0, head_yaw=6.0,       # eager excited grin looking right at his toy racer!
        clav_lift_l=10.0, clav_lift_r=12.0, clav_fwd_l=16.0, clav_fwd_r=18.0,
        foot_l_xy=( 0.130, -0.074), foot_r_xy=(-0.130,  0.064),
        foot_l_z=0.0, foot_r_z=0.0,
        foot_l_pitch=0.0, foot_r_pitch=0.0,
        foot_l_yaw=12.0, foot_r_yaw=-16.0,
        ball_l_flat=False, ball_r_flat=False,
        knee_l_bias=Vector(( 0.17, -0.39, -0.06)),
        knee_r_bias=Vector((-0.17, -0.39, -0.06)),
        # Left palm cupped flat/up holding the bright red wind-up toy racer clearly out in front of chest!
        hand_l_tgt=Vector(( 0.080, -0.268, 0.578)),
        elbow_l_off=Vector(( 0.26,  0.10, -0.14)),
        hand_aim_l=Vector((-0.14, -0.96,  0.22)),
        palm_l=Vector((-0.26, -0.12,  0.96)),                # palm UP cradling toy racer flat!
        hand_curl_l=0.32, hand_spread_l=0.26, grip_l='racer_cradle',
        # Right fingers positioned cleanly atop the gleaming rear-roof brass wind-up butterfly key!
        hand_r_tgt=Vector((-0.056, -0.238, 0.618)),
        elbow_r_off=Vector((-0.28,  0.08, -0.04)),
        hand_aim_r=Vector(( 0.36, -0.88,  0.28)),
        palm_r=Vector(( 0.72, -0.16, -0.68)),
        hand_curl_r=0.72, hand_spread_r=0.18, grip_r='key_twist',
        pouch_out_deg=8.0, pouch_back_deg=2.0,
    )

    # Crank twist PEAK (wrist rolled cleanly + right elbow lifted crisp click + shoulders bobbing!)
    crank_twist = dict(crank_base)
    crank_twist["pelvis_dz"] = -0.068
    crank_twist["spine_roll"] = 6.5
    crank_twist["head_roll"] = -11.0
    crank_twist["head_pitch"] = -7.0
    crank_twist["clav_lift_r"] = 20.0
    crank_twist["hand_l_tgt"] = Vector(( 0.082, -0.270, 0.584))
    crank_twist["hand_r_tgt"] = Vector((-0.064, -0.234, 0.636))
    crank_twist["elbow_r_off"] = Vector((-0.30,  0.04,  0.08))   # crisp cranking elbow flare!
    crank_twist["hand_aim_r"] = Vector(( 0.40, -0.86,  0.30))
    crank_twist["palm_r"]     = Vector(( 0.34,  0.26,  0.90))    # crisp anatomical wrist crank turn (<=56d twist!)

    # Eager grin ready-to-race anticipation beat (f21..f22)
    grin_pop = dict(hold0)
    grin_pop["pelvis_dz"] = -0.066
    grin_pop["head_pitch"] = 14.0
    grin_pop["head_roll"] = -8.0

    if u < 0.30:
        # f1..f8: Raises toy racer into cupped left palm & grabs brass key with right fingers
        return blend_pose_dicts(ready, crank_base, smoothstep(u / 0.30))
    elif u < 0.58:
        # f9..f14: CRANK TWIST #1 (peaks right at f14 -> u=0.565 for QA Panel 1!)
        s = (u - 0.30) / 0.28
        return blend_pose_dicts(crank_base, crank_twist, ease_out_cubic(s))
    elif u < 0.67:
        # f15..f16: Quick clicking reset pinch on brass key
        s = (u - 0.58) / 0.09
        return blend_pose_dicts(crank_twist, crank_base, smoothstep(s))
    elif u < 0.84:
        # f17..f20: CRANK TWIST #2 (extra eager clicking crank!)
        s = (u - 0.67) / 0.17
        res = blend_pose_dicts(crank_base, crank_twist, ease_out_cubic(s))
        res["pelvis_dz"] -= 0.008 * s
        return res
    elif u < 0.92:
        # f21..f22: Eager grin pop looking down the race lane
        return blend_pose_dicts(crank_twist, grin_pop, smoothstep((u - 0.84) / 0.08))
    else:
        # f23..f24: Drops cleanly into Racer_HoldLoop(0.0)
        return blend_pose_dicts(grin_pop, hold0, smoothstep((u - 0.92) / 0.08))


def eval_racer_launch(u):
    """
    3. AN_C09_Manoy_Racer_Launch (1..30, non-loop):
      f1..f10  : Drops smoothly into an athletic track-starter crouch
      f11..f16 : Sets wind-up racer flat onto pavement & gives a quick forward FLICK-RELEASE (hands cleanly ~Z=0.10m, zero knee/thigh clip!)
      f17..f23 : Watches it zoom off with a pumped right fist!
      f24..f30 : Springs cleanly back upright to grounded ready stance!
    (QA PANEL 2 at f14 -> u = 13/29 ~ 0.4483 -> PEAK low track-starter flick-release!)
    """
    hold0 = eval_racer_hold_loop(0.0)
    ready = eval_manoy_ready(0.0)

    # Athletic track-starter crouch planting racer flat onto asphalt (f9..f11)
    crouch_plant = dict(
        pelvis_dx=0.012, pelvis_dy=-0.025, pelvis_dz=-0.228,
        pelvis_pitch=-27.0, pelvis_roll=-3.0, pelvis_yaw=-10.0,
        spine_pitch=-25.0, spine_roll=3.0, spine_yaw=10.0,
        head_pitch=34.0, head_roll=-5.0, head_yaw=4.0,       # eager eyes locked downrange!
        clav_lift_l=4.0, clav_lift_r=2.0, clav_fwd_l=22.0, clav_fwd_r=24.0,
        # Wide open sprinter-starter base: left foot wide-left opening a clean unobstructed launch lane!
        foot_l_xy=( 0.185, -0.090),
        foot_r_xy=(-0.158,  0.145),
        foot_l_z=0.0, foot_r_z=0.024,
        foot_l_pitch=0.0, foot_r_pitch=-20.0,
        foot_l_yaw=18.0, foot_r_yaw=-18.0,
        ball_l_flat=False, ball_r_flat=True,
        knee_l_bias=Vector(( 0.28, -0.34, -0.02)),
        knee_r_bias=Vector((-0.26, -0.24, -0.14)),
        # Left hand poised cleanly outside left knee (zero clip!), right hand gripping rear of racer on street!
        hand_l_tgt=Vector(( 0.155, -0.245, 0.165)),
        elbow_l_off=Vector(( 0.26,  0.08,  0.10)),
        hand_aim_l=Vector((-0.10, -0.86, -0.50)),
        palm_l=Vector((-0.30, -0.35, -0.88)),
        hand_curl_l=0.22, hand_spread_l=0.45, grip_l='open',
        hand_r_tgt=Vector((-0.060, -0.310, 0.112)),
        elbow_r_off=Vector((-0.24,  0.10,  0.10)),
        hand_aim_r=Vector(( 0.04, -0.96, -0.28)),
        palm_r=Vector(( 0.24, -0.26, -0.94)),
        hand_curl_r=0.46, hand_spread_r=0.24, grip_r='racer_cradle',
        pouch_out_deg=15.0, pouch_back_deg=4.0,
    )

    # QUICK FORWARD FLICK-RELEASE! (Peak f14 -> u=0.4483, QA Panel 2!)
    crouch_flick = dict(crouch_plant)
    crouch_flick["pelvis_dx"] = 0.018
    crouch_flick["pelvis_dy"] = -0.056
    crouch_flick["pelvis_dz"] = -0.236
    crouch_flick["pelvis_pitch"] = -29.0
    crouch_flick["pelvis_yaw"] = 10.0
    crouch_flick["spine_pitch"] = -25.0
    crouch_flick["spine_yaw"] = 12.0
    crouch_flick["head_pitch"] = 40.0
    crouch_flick["head_yaw"] = -12.0
    crouch_flick["clav_lift_l"] = 14.0
    crouch_flick["clav_fwd_l"] = 2.0
    crouch_flick["clav_fwd_r"] = 28.0
    # Left arm sweeps clean out-back-left for sprinter balance, right hand flicks flat forward right at Z~0.10m!
    crouch_flick["hand_l_tgt"] = Vector(( 0.252, -0.140, 0.285))
    crouch_flick["elbow_l_off"] = Vector(( 0.28,  0.18,  0.04))
    crouch_flick["hand_aim_l"] = Vector(( 0.72, -0.48, -0.50))
    crouch_flick["palm_l"]     = Vector((-0.34, -0.44, -0.82))
    crouch_flick["hand_r_tgt"] = Vector((-0.056, -0.398, 0.098))   # wrist 0.098m -> fingertips flicking right at Z~0.082m!
    crouch_flick["elbow_r_off"] = Vector((-0.22,  0.04,  0.14))
    crouch_flick["hand_aim_r"] = Vector(( 0.04, -0.99, -0.08))
    crouch_flick["palm_r"]     = Vector(( 0.20, -0.10, -0.97))
    crouch_flick["hand_curl_r"] = 0.08
    crouch_flick["hand_spread_r"] = 0.68
    crouch_flick["grip_r"] = 'open'
    crouch_flick["pouch_out_deg"] = 16.0
    crouch_flick["pouch_back_deg"] = -6.0

    # Pumped fist watching the racer zoom off downrange! (f17..f23)
    fist_cheer = dict(
        pelvis_dx=0.016, pelvis_dy=-0.032, pelvis_dz=-0.068,
        pelvis_pitch=-11.0, pelvis_roll=-4.0, pelvis_yaw=14.0,
        spine_pitch=-4.0, spine_roll=5.0, spine_yaw=12.0,
        head_pitch=16.0, head_roll=-8.0, head_yaw=-16.0,     # cheering watching it zoom!
        clav_lift_l=8.0, clav_lift_r=22.0, clav_fwd_l=2.0, clav_fwd_r=14.0,
        foot_l_xy=( 0.142, -0.105),
        foot_r_xy=(-0.145,  0.125),
        foot_l_z=0.0, foot_r_z=0.0,
        foot_l_pitch=0.0, foot_r_pitch=0.0,
        foot_l_yaw=14.0, foot_r_yaw=-16.0,
        ball_l_flat=False, ball_r_flat=False,
        knee_l_bias=Vector(( 0.18, -0.40, -0.05)),
        knee_r_bias=Vector((-0.18, -0.38, -0.05)),
        hand_l_tgt=Vector(( 0.220, -0.100, 0.560)),
        elbow_l_off=Vector(( 0.26,  0.16, -0.10)),
        hand_aim_l=Vector(( 0.35, -0.76, -0.54)),
        palm_l=Vector((-0.82, -0.28, -0.48)),
        hand_curl_l=0.65, hand_spread_l=0.18, grip_l='pump_fist',
        # Right fist pumped energetically up-forward cheering the toy racer!
        hand_r_tgt=Vector((-0.165, -0.215, 0.725)),
        elbow_r_off=Vector((-0.28,  0.08, -0.14)),
        hand_aim_r=Vector((-0.10, -0.68,  0.72)),
        palm_r=Vector(( 0.88, -0.18,  0.42)),
        hand_curl_r=0.92, hand_spread_r=0.10, grip_r='pump_fist',
        pouch_out_deg=10.0, pouch_back_deg=-4.0,
    )

    if u < 0.33:
        # f1..f10: Drops smoothly into athletic track-starter crouch
        s = smoothstep(u / 0.33)
        res = blend_pose_dicts(hold0, crouch_plant, s)
        res["foot_l_z"] = 0.028 * math.sin(s * math.pi)
        res["ball_r_flat"] = s > 0.35
        return res
    elif u < 0.53:
        # f11..f16: Quick forward flick-release along the asphalt (Panel 2 at f14 -> u=0.4483!)
        s = (u - 0.33) / 0.20
        se = ease_out_cubic(min(1.0, s * 1.45))
        res = blend_pose_dicts(crouch_plant, crouch_flick, se)
        res["grip_r"] = 'open' if s > 0.22 else 'racer_cradle'
        return res
    elif u < 0.77:
        # f17..f23: Watches it zoom off with a pumped fist!
        s = (u - 0.53) / 0.24
        se = ease_out_cubic(s)
        res = blend_pose_dicts(crouch_flick, fist_cheer, se)
        # Level right foot flat BEFORE heel lands on concrete!
        res["foot_r_pitch"] = lerp(-20.0, 0.0, smoothstep(min(1.0, s * 1.8)))
        res["foot_r_z"] = lerp(0.024, 0.0, smoothstep(s))
        res["ball_r_flat"] = s < 0.35
        return res
    else:
        # f24..f30: Springs cleanly back upright to grounded ready stance!
        s = smoothstep((u - 0.77) / 0.23)
        res = blend_pose_dicts(fist_cheer, ready, s)
        res["pelvis_dz"] = min(-0.020, res["pelvis_dz"] + 0.016 * math.sin(s * math.pi))
        return res


# ===========================================================================
# SKILL 2 — YOU'RE IT! BUFF CAST (TayaBuff_Cast 28f)
# Slingshot fork palm-slap charging 3 tag pips -> bold double-jab "TAG — YOU'RE IT!" point!
# ===========================================================================
def eval_taya_buff_cast(u):
    """
    4. AN_C09_Manoy_TayaBuff_Cast (1..28, non-loop):
      f1..f9   : Pumps left slingshot hand up & slaps right palm crisply onto the fork (charging 3 tag pips!)
      f10..f19 : Whips right hand forward in an unmistakable playful "TAG — YOU'RE IT!" double-jab finger point
                 downrange (-Y) with energetic chest pop!
      f20..f28 : Crisp athletic return to ready stance!
    (QA PANEL 3 at f14 -> u = 13/27 ~ 0.4815 -> PEAK "TAG — YOU'RE IT!" finger point!)
    """
    ready = eval_manoy_ready(0.0)
    ready_ss = dict(ready)
    ready_ss["grip_l"] = 'slingshot_hold'

    # f1..f5: Wind-up pumping left slingshot hand up & cocking right open palm wide to slap!
    slap_wind = dict(
        pelvis_dx=0.016, pelvis_dy=0.008, pelvis_dz=-0.068,
        pelvis_pitch=-9.0, pelvis_roll=-4.0, pelvis_yaw=10.0,
        spine_pitch=-7.0, spine_roll=4.5, spine_yaw=-14.0,
        head_pitch=6.0, head_roll=-6.0, head_yaw=10.0,
        clav_lift_l=14.0, clav_lift_r=14.0, clav_fwd_l=14.0, clav_fwd_r=-6.0,
        foot_l_xy=( 0.128, -0.072), foot_r_xy=(-0.128,  0.062),
        foot_l_z=0.0, foot_r_z=0.0,
        foot_l_pitch=0.0, foot_r_pitch=0.0,
        foot_l_yaw=12.0, foot_r_yaw=-16.0,
        ball_l_flat=False, ball_r_flat=False,
        knee_l_bias=Vector(( 0.17, -0.39, -0.06)),
        knee_r_bias=Vector((-0.17, -0.39, -0.06)),
        hand_l_tgt=Vector(( 0.145, -0.205, 0.675)),
        elbow_l_off=Vector(( 0.26,  0.08, -0.14)),
        hand_aim_l=Vector((-0.14, -0.72,  0.68)),
        palm_l=Vector((-0.90, -0.24, -0.36)),
        hand_curl_l=0.80, hand_spread_l=0.14, grip_l='slingshot_hold',
        hand_r_tgt=Vector((-0.205, -0.155, 0.725)),
        elbow_r_off=Vector((-0.28,  0.12, -0.12)),
        hand_aim_r=Vector(( 0.36, -0.82,  0.44)),
        palm_r=Vector(( 0.88, -0.36, -0.30)),
        hand_curl_r=0.08, hand_spread_r=0.45, grip_r='slap_palm',
        pouch_out_deg=9.0, pouch_back_deg=3.0,
    )

    # f7..f9: CRISP PALM SLAP ONTO SLINGSHOT FORK! (Charging the 3 tag pips!)
    fork_slap = dict(slap_wind)
    fork_slap["pelvis_dz"] = -0.056
    fork_slap["spine_yaw"] = 8.0
    fork_slap["head_pitch"] = 10.0
    fork_slap["clav_fwd_r"] = 22.0
    fork_slap["hand_l_tgt"] = Vector(( 0.122, -0.222, 0.682))
    fork_slap["hand_r_tgt"] = Vector(( 0.036, -0.242, 0.724))   # crisp palm slap right atop left slingshot fork!
    fork_slap["elbow_r_off"] = Vector((-0.22,  0.06, -0.12))
    fork_slap["hand_aim_r"] = Vector(( 0.62, -0.74,  0.24))
    fork_slap["palm_r"]     = Vector(( 0.38, -0.24, -0.89))
    fork_slap["grip_r"]     = 'slap_palm'

    # f12..f14: PEAK "TAG — YOU'RE IT!" BOLD FORWARD FINGER-POINT JAB! (QA PANEL 3 at f14 -> u=0.4815!)
    youre_it_jab = dict(
        pelvis_dx=0.018, pelvis_dy=-0.042, pelvis_dz=-0.026,
        pelvis_pitch=-6.0, pelvis_roll=-4.5, pelvis_yaw=16.0,
        spine_pitch=7.0, spine_roll=6.0, spine_yaw=18.0,        # energetic chest pop + cheeky twist!
        head_pitch=10.0, head_roll=-9.0, head_yaw=-26.0,        # bold grinning eye-lock dead downrange!
        clav_lift_l=16.0, clav_lift_r=18.0, clav_fwd_l=-4.0, clav_fwd_r=26.0,
        foot_l_xy=( 0.132, -0.105),
        foot_r_xy=(-0.134,  0.095),
        foot_l_z=0.0, foot_r_z=0.016,                           # bouncy sprinter back-heel pop on flat toe-ball!
        foot_l_pitch=0.0, foot_r_pitch=-16.0,
        foot_l_yaw=12.0, foot_r_yaw=-14.0,
        ball_l_flat=False, ball_r_flat=True,
        knee_l_bias=Vector(( 0.16, -0.41, -0.06)),
        knee_r_bias=Vector((-0.17, -0.37, -0.07)),
        # Left slingshot hand held proudly OUT-LEFT & clear of face/ear (huge crisp silhouette daylight gap!)
        hand_l_tgt=Vector(( 0.295,  0.020, 0.618)),
        elbow_l_off=Vector(( 0.30,  0.18, -0.14)),
        hand_aim_l=Vector(( 0.48, -0.42,  0.76)),
        palm_l=Vector((-0.82, -0.36, -0.44)),
        hand_curl_l=0.80, hand_spread_l=0.14, grip_l='slingshot_hold',
        # Right arm WHIPPED STRAIGHT FORWARD in unmistakable playful "YOU'RE IT!" index-finger jab!
        hand_r_tgt=Vector((-0.088, -0.365, 0.728)),
        elbow_r_off=Vector((-0.24,  0.00, -0.14)),
        hand_aim_r=Vector(( 0.04, -0.99,  0.10)),
        palm_r=Vector(( 0.88, -0.10, -0.46)),                   # thumb tucked cleanly, index aiming razor-sharp downrange!
        hand_curl_r=0.98, hand_spread_r=0.08, grip_r='point_youre_it',
        pouch_out_deg=11.0, pouch_back_deg=-6.0,
    )

    # Quick cock-back between Jab 1 and Jab 2 (f15..f16)
    jab_recoil = dict(youre_it_jab)
    jab_recoil["pelvis_dz"] = -0.044
    jab_recoil["spine_pitch"] = 3.0
    jab_recoil["hand_r_tgt"] = Vector((-0.118, -0.258, 0.728))
    jab_recoil["hand_aim_r"] = Vector(( 0.06, -0.96,  0.26))

    # Jab 2: emphatic second playful double-jab point! (f17..f19)
    youre_it_jab2 = dict(youre_it_jab)
    youre_it_jab2["pelvis_dz"] = -0.020
    youre_it_jab2["spine_pitch"] = 9.0
    youre_it_jab2["head_roll"] = -12.0
    youre_it_jab2["hand_r_tgt"] = Vector((-0.066, -0.338, 0.752))

    if u < 0.16:
        # f1..f5: Wind-up lifting left slingshot hand & cocking right slapping palm
        return blend_pose_dicts(ready_ss, slap_wind, smoothstep(u / 0.16))
    elif u < 0.30:
        # f6..f9: CRISP PALM SLAP ONTO SLINGSHOT FORK!
        s = ease_out_cubic((u - 0.16) / 0.14)
        return blend_pose_dicts(slap_wind, fork_slap, s)
    elif u < 0.50:
        # f10..f14: WHIPS RIGHT HAND FORWARD -> JAB #1 "TAG — YOU'RE IT!" (Panel 3 at f14 -> u=0.4815!)
        s = (u - 0.30) / 0.20
        se = ease_out_cubic(min(1.0, s * 1.30))
        res = blend_pose_dicts(fork_slap, youre_it_jab, se)
        res["grip_r"] = 'point_youre_it' if s > 0.20 else 'slap_palm'
        res["ball_r_flat"] = se > 0.25
        return res
    elif u < 0.58:
        # f15..f16: Snappy double-jab cock-back!
        return blend_pose_dicts(youre_it_jab, jab_recoil, smoothstep((u - 0.50) / 0.08))
    elif u < 0.69:
        # f17..f19: Emphatic JAB #2 double-jab point!
        return blend_pose_dicts(jab_recoil, youre_it_jab2, ease_out_cubic((u - 0.58) / 0.11))
    else:
        # f20..f28: Crisp athletic bounce back to ready stance!
        s = (u - 0.69) / 0.31
        res = blend_pose_dicts(youre_it_jab2, ready_ss, smoothstep(s))
        res["foot_r_pitch"] = lerp(-16.0, 0.0, smoothstep(min(1.0, s * 1.9)))
        res["foot_r_z"] = lerp(0.016, 0.0, smoothstep(s))
        res["ball_r_flat"] = s < 0.35
        return res


# ===========================================================================
# SKILL 3 — KARILING TIRE ROLL (Equip 24f, HoldLoop 48f, PushCast 32f)
# Classic Filipino street-race bicycle tire + bamboo pusher stick!
# ===========================================================================
def eval_kariling_hold_loop(u):
    """
    6. AN_C09_Manoy_Kariling_HoldLoop (1..48, SEAMLESS LOOP f1 == f48!):
    Classic Filipino Kariling street-race starting stance!
      - Leaning eagerly forward like a sprinter on the starting line
      - Left hand reaching cleanly across-forward to steady top rim of upright rubber tire on his right side
      - Right hand gripping bamboo pusher stick poised behind the tire tread
      - Rocking eagerly on the balls of his feet!
    (QA PANEL 4 at f12 -> u = 11/47 ~ 0.2340!)
    """
    w  = u * 2.0 * math.pi
    s1 = math.sin(w)
    c1 = math.cos(w)
    c2 = math.cos(2.0 * w)
    rock = 0.5 - 0.5 * c2            # eager forward-back sprinter rock on the balls of his feet!

    return dict(
        pelvis_dx=-0.016 + 0.008 * s1,
        pelvis_dy=-0.014 - 0.014 * rock,
        pelvis_dz=-0.104 + 0.012 * c2,
        pelvis_pitch=-18.0 - 2.5 * rock,
        pelvis_roll=4.0 + 1.8 * s1,
        pelvis_yaw=-19.0 + 3.0 * s1,              # athletic sprinter angle bringing left shoulder forward cleanly!
        spine_pitch=-15.0 - 2.0 * rock,
        spine_roll=-3.0 - 1.5 * s1,
        spine_yaw=-15.0 + 2.5 * s1,
        head_pitch=28.0 + 2.5 * rock,             # eyes sighted keenly dead-straight down the race track!
        head_roll=-5.0 + 2.0 * s1,
        head_yaw=32.0 - 5.0 * s1,
        clav_lift_l=8.0 + 2.5 * rock,
        clav_lift_r=10.0 + 2.5 * rock,
        clav_fwd_l=20.0,
        clav_fwd_r=-4.0 - 2.0 * rock,
        foot_l_xy=( 0.132, -0.108),
        foot_r_xy=(-0.138,  0.122),
        foot_l_z=0.0,
        foot_r_z=0.012 + 0.010 * rock,            # eager sprinter heel-rock on firmly planted flat toe-ball!
        foot_l_pitch=0.0,
        foot_r_pitch=-10.0 - 8.0 * rock,
        foot_l_yaw=10.0, foot_r_yaw=-20.0,
        ball_l_flat=False, ball_r_flat=True,
        knee_l_bias=Vector(( 0.17, -0.42, -0.05)),
        knee_r_bias=Vector((-0.18, -0.34, -0.08)),
        # Left hand reaching cleanly ahead of torso to steady the top-front rubber rim of the upright tire!
        hand_l_tgt=Vector((-0.118 + 0.006 * s1, -0.302 - 0.006 * rock, 0.440 + 0.008 * c2)),
        elbow_l_off=Vector(( 0.22, -0.02, -0.08)),
        hand_aim_l=Vector((-0.44, -0.84, -0.32)),
        palm_l=Vector((-0.26, -0.28, -0.92)),     # palm downward gripping/steadying the tire's top tread!
        hand_curl_l=0.42, hand_spread_l=0.48, grip_l='tire_steady',
        # Authentic Filipino Kariling grip: right hand poised higher beside right hip/ribs with subtle rhythmic
        # anticipation wrist-tap cradling the bamboo Y-fork cleanly onto the TOP-BACK rubber tread (~10:30 o'clock)!
        hand_r_tgt=Vector((-0.212 - 0.006 * s1, -0.018 - 0.014 * rock, 0.522 + 0.010 * c2)),
        elbow_r_off=Vector((-0.28,  0.18,  0.06)),
        hand_aim_r=Vector(( 0.16, -0.92, -0.34)), # stick angled cleanly forward-down onto TOP-BACK rubber tread!
        palm_r=Vector(( 0.88, -0.14, -0.45)),
        hand_curl_r=0.86, hand_spread_r=0.12, grip_r='stick_grip',
        blink_l=0.0, blink_r=0.0,
        pouch_out_deg=11.0 + 2.5 * rock, pouch_back_deg=-4.0 * rock,
    )


def eval_kariling_equip(u):
    """
    5. AN_C09_Manoy_Kariling_Equip (1..24, non-loop):
      f1..f14  : Sets his upright rubber bicycle tire beside right hip with left hand steadying top rim
                 and right hand seating the bamboo kariling pusher stick onto the TOP-BACK rubber tread!
      f15..f24 : Quick eager rhythmic wrist-tap on top-back tread & settles into Kariling_HoldLoop sprinter stance!
    """
    ready = eval_manoy_ready(0.0)
    hold0 = eval_kariling_hold_loop(0.0)

    tire_set = dict(hold0)
    tire_set["pelvis_dz"] = -0.072
    tire_set["pelvis_pitch"] = -12.0
    tire_set["spine_pitch"] = -10.0
    tire_set["head_pitch"] = 8.0
    tire_set["foot_r_z"] = 0.0
    tire_set["foot_r_pitch"] = 0.0
    tire_set["ball_r_flat"] = False
    tire_set["hand_l_tgt"] = Vector((-0.088, -0.265, 0.485))
    tire_set["hand_r_tgt"] = Vector((-0.222, -0.032, 0.558))
    tire_set["hand_aim_r"] = Vector(( 0.18, -0.88, -0.44))

    stick_tap = dict(hold0)
    stick_tap["pelvis_dz"] = -0.114
    stick_tap["hand_r_tgt"] = Vector((-0.184, -0.116, 0.502))
    stick_tap["hand_aim_r"] = Vector(( 0.14, -0.94, -0.30))

    if u < 0.46:
        s = smoothstep(u / 0.46)
        res = blend_pose_dicts(ready, tire_set, s)
        res["foot_l_z"] = 0.026 * math.sin(s * math.pi)
        return res
    elif u < 0.72:
        return blend_pose_dicts(tire_set, hold0, ease_out_cubic((u - 0.46) / 0.26))
    elif u < 0.86:
        # Crisp test-tap of bamboo pusher stick against rear tire tread!
        return blend_pose_dicts(hold0, stick_tap, ease_out_cubic((u - 0.72) / 0.14))
    else:
        return blend_pose_dicts(stick_tap, hold0, smoothstep((u - 0.86) / 0.14))


def eval_kariling_push_cast(u):
    """
    7. AN_C09_Manoy_Kariling_PushCast (1..32, non-loop):
      f1..f7   : Coils back slightly drawing bamboo pusher stick back while left hand steadies tire
      f8..f15  : EXPLOSIVE SPRINTER LUNGE onto left foot driving bamboo pusher stick forcefully forward launching tire!
      f16..f23 : Athletic follow-through lean watching tire rocket straight downrange!
      f24..f32 : Crisp athletic recovery to ready stance!
    (QA PANEL 5 at f14 -> u = 13/31 ~ 0.4194 -> PEAK explosive stick shove!)
    """
    hold0 = eval_kariling_hold_loop(0.0)
    ready = eval_manoy_ready(0.0)

    # f1..f7: Athletic sprinter coil drawing right bamboo pusher arm back!
    shove_coil = dict(hold0)
    shove_coil["pelvis_dx"] = -0.020
    shove_coil["pelvis_dy"] = 0.022
    shove_coil["pelvis_dz"] = -0.126
    shove_coil["pelvis_pitch"] = -16.0
    shove_coil["pelvis_yaw"] = -26.0
    shove_coil["spine_pitch"] = -14.0
    shove_coil["spine_yaw"] = -22.0
    shove_coil["head_pitch"] = 24.0
    shove_coil["head_yaw"] = 44.0
    shove_coil["clav_fwd_r"] = -14.0
    shove_coil["hand_l_tgt"] = Vector((-0.098, -0.278, 0.438))
    shove_coil["hand_r_tgt"] = Vector((-0.224,  0.044, 0.556))   # stick coiled cleanly high behind TOP-BACK tread!
    shove_coil["elbow_r_off"] = Vector((-0.28,  0.20,  0.08))
    shove_coil["hand_aim_r"] = Vector(( 0.16, -0.90, -0.40))
    shove_coil["pouch_out_deg"] = 12.0
    shove_coil["pouch_back_deg"] = -6.0

    # f8..f15: EXPLOSIVE KARILING TOP-BACK TREAD PUSH-WHIP LAUNCH! (Peak f14 -> u=0.4194, QA Panel 5!)
    shove_peak = dict(
        pelvis_dx=0.018, pelvis_dy=-0.088, pelvis_dz=-0.138,
        pelvis_pitch=-23.0, pelvis_roll=-4.0, pelvis_yaw=14.0,
        spine_pitch=-19.0, spine_roll=3.0, spine_yaw=16.0,       # authentic low Filipino street-runner drive forward!
        head_pitch=34.0, head_roll=-5.0, head_yaw=-26.0,         # fierce racer eyes locked straight downrange!
        clav_lift_l=14.0, clav_lift_r=15.0, clav_fwd_l=-10.0, clav_fwd_r=26.0,
        # Hard explosive sprinter lunge onto planted flat left foot, back right heel driving off flat toe-ball!
        foot_l_xy=( 0.135, -0.175),
        foot_r_xy=(-0.142,  0.180),
        foot_l_z=0.0, foot_r_z=0.028,
        foot_l_pitch=0.0, foot_r_pitch=-22.0,
        foot_l_yaw=8.0, foot_r_yaw=-14.0,
        ball_l_flat=False, ball_r_flat=True,
        knee_l_bias=Vector(( 0.16, -0.45, -0.04)),
        knee_r_bias=Vector((-0.16, -0.32, -0.12)),
        # Left arm sweeps clean wide-back-left out of tire's lane for athletic sprinter counter-balance!
        hand_l_tgt=Vector(( 0.258,  0.025, 0.548)),
        elbow_l_off=Vector(( 0.26,  0.18, -0.14)),
        hand_aim_l=Vector(( 0.80,  0.46, -0.38)),
        palm_l=Vector((-0.26, -0.82, -0.50)),
        hand_curl_l=0.14, hand_spread_l=0.68, grip_l='open',
        # Right arm DRIVES BAMBOO STICK FORWARD WITH WRIST-SNAP TOP-SPIN ALONG TOP-BACK TREAD!
        hand_r_tgt=Vector((-0.122, -0.354, 0.468)),
        elbow_r_off=Vector((-0.24, -0.02, -0.02)),
        hand_aim_r=Vector(( 0.04, -0.96, -0.26)),
        palm_r=Vector(( 0.86, -0.12, -0.49)),
        hand_curl_r=0.88, hand_spread_r=0.12, grip_r='stick_grip',
        pouch_out_deg=14.0, pouch_back_deg=-9.0,
    )

    # f16..f23: Athletic follow-through lean watching tire rocket downrange!
    follow_through = dict(shove_peak)
    follow_through["pelvis_dy"] = -0.075
    follow_through["pelvis_dz"] = -0.112
    follow_through["spine_pitch"] = -14.0
    follow_through["head_pitch"] = 30.0
    follow_through["hand_l_tgt"] = Vector(( 0.245,  0.005, 0.562))
    follow_through["hand_r_tgt"] = Vector((-0.124, -0.340, 0.502))
    follow_through["hand_aim_r"] = Vector(( 0.04, -0.97, -0.20))

    if u < 0.21:
        # f1..f7: Sprinter coil back
        return blend_pose_dicts(hold0, shove_coil, smoothstep(u / 0.21))
    elif u < 0.46:
        # f8..f15: EXPLOSIVE KARILING LAUNCH SHOVE! (Panel 5 at f14 -> u=0.4194!)
        s = (u - 0.21) / 0.25
        se = ease_out_cubic(min(1.0, s * 1.25))
        res = blend_pose_dicts(shove_coil, shove_peak, se)
        # Clean brisk forward left-foot lunge step landing flat before peak!
        res["foot_l_z"] = 0.032 * math.sin(min(1.0, s * 1.6) * math.pi)
        return res
    elif u < 0.72:
        # f16..f23: Athletic follow-through lean
        return blend_pose_dicts(shove_peak, follow_through, smoothstep((u - 0.46) / 0.26))
    else:
        # f24..f32: Crisp recovery leveling right foot flat & returning to ready stance!
        s = (u - 0.72) / 0.28
        res = blend_pose_dicts(follow_through, ready, smoothstep(s))
        res["foot_r_pitch"] = lerp(-22.0, 0.0, smoothstep(min(1.0, s * 1.8)))
        res["foot_r_z"] = lerp(0.028, 0.0, smoothstep(s))
        res["ball_r_flat"] = s < 0.35
        return res


# ===========================================================================
# SHARED TARGET CLIP (Portable across ALL 12 Canonical Youngstars!)
# Skirt-safe (C05_Oriang 3-seg, C07_Kikay 2-seg, C01_Narda) & pouch_swing-safe!
# Zero floor sinking (min_z >= -0.008 m) across every single kid!
# ===========================================================================
def eval_target_kariling_knockdown(u):
    """
    8. AN_C09_Manoy_Target_Kariling_Knockdown (1..34, non-loop -> 1.13s covering exact 1.0s knockdown!, proportional=True):
    Swept off their feet by Manoy's rolling Kariling tire!
      f1..f7   : Tire clips shins -> feet kick up briefly forward as hips drop sharply onto their seat
                 with arms bracing cleanly behind on the asphalt (ZERO mesh sinking below Z=0.000m!)
      f8..f21  : Dazed seated butt-flop / stunned sprawl on the street (1.0s readable knockdown silhouette!),
                 head shaking dizzily while hands brace against the concrete.
      f22..f34 : Brisk athletic scramble-up pushing off hands and knees back to upright standing stance (f34 flat soles)!
    (QA PANEL 6 at f14 -> u = 13/33 ~ 0.3939 -> peak hilarious dazed seated butt-flop!)
    """
    ready = eval_shared_ready(0.0)

    # f4..f5 (u~0.10): TIRE CLIPS SHINS! Feet kick skyward forward as hips drop sharply toward concrete!
    sweep_kick = dict(
        proportional=True,
        pelvis_dx=0.010, pelvis_dy=0.042, pelvis_dz=-0.165,
        seat_z_target=0.255, seat_z_blend=0.55,
        pelvis_pitch=22.0, pelvis_roll=-4.0, pelvis_yaw=-6.0,
        spine_pitch=16.0, spine_roll=-4.0, spine_yaw=-6.0,
        head_pitch=16.0, head_roll=10.0, head_yaw=8.0,
        clav_lift_l=18.0, clav_lift_r=18.0, clav_fwd_l=-16.0, clav_fwd_r=-16.0,
        # Feet swept clean up off the pavement forward!
        foot_l_xy=( 0.142, -0.255), foot_r_xy=(-0.136, -0.220),
        foot_l_z=0.148, foot_r_z=0.118,
        foot_l_pitch=38.0, foot_r_pitch=32.0,                   # toes kicked UP in surprise!
        foot_l_yaw=14.0, foot_r_yaw=-14.0,
        ball_l_flat=False, ball_r_flat=False,
        knee_l_bias=Vector(( 0.20, -0.34,  0.18)),
        knee_r_bias=Vector((-0.20, -0.34,  0.16)),
        # Arms flinging outward-back preparing to catch fall!
        hand_l_tgt=Vector(( 0.255,  0.115, 0.255)),
        hand_r_tgt=Vector((-0.255,  0.115, 0.255)),
        hand_ground_l=0.65, hand_ground_r=0.65,
        elbow_l_off=Vector(( 0.24,  0.16,  0.10)),
        elbow_r_off=Vector((-0.24,  0.16,  0.10)),
        hand_aim_l=Vector(( 0.58,  0.48, -0.66)),
        hand_aim_r=Vector((-0.58,  0.48, -0.66)),
        palm_l=Vector((-0.25, -0.28, -0.92)),
        palm_r=Vector(( 0.25, -0.28, -0.92)),
        hand_curl_l=0.06, hand_spread_l=0.92, grip_l='open',
        hand_curl_r=0.06, hand_spread_r=0.92, grip_r='open',
        blink_l=0.85, blink_r=0.85,
        pouch_out_deg=16.0, pouch_back_deg=-10.0,
        skirt_billow=16.0, skirt_swish_yaw=-8.0,
        skirt_wave_phase=0.8, skirt_wave_amp=4.0,
        skirt_wind_xy=(0.0, -5.0),
    )

    # f8..f21: DAZED SEATED BUTT-FLOP / STUNNED SPRAWL ON THE ASPHALT!
    # seat_z_target = 0.148 m (+ 0.012m skirt cushion on 3-seg Oriang/Narda) guarantees ZERO butt/skirt floor sinking!
    # Hands anchored safely on the concrete behind hips (wrist Z = 0.095 m, palms braced flat -> fingertips Z ~ 0.01-0.03 m!)
    def make_dazed_sprawl(s_phase):
        # Smooth dizzy head-shake & subtle stunned torso sway across f8..f21!
        # At f14 (u = 13/33 = 0.3939 -> s_phase ~ 0.485): sin(w_d) hits crisp iconic tilted daze!
        w_d = s_phase * 2.4 * math.pi
        dizzy_s = math.sin(w_d)
        dizzy_c = math.cos(w_d)
        # Tiny initial landing thump cushion at start of seated phase (f7..f9)
        thump = math.exp(-s_phase * 7.5) * math.sin(s_phase * 14.0)

        return dict(
            proportional=True,
            pelvis_dx=0.012 * dizzy_s,
            pelvis_dy=0.068,
            pelvis_dz=-0.320,
            seat_z_target=0.148 + 0.008 * max(0.0, thump),
            seat_z_blend=1.0,
            pelvis_pitch=24.0 + 2.0 * dizzy_c,                  # reclined comfortably back onto bracing arms!
            pelvis_roll=-4.5 * dizzy_s,
            pelvis_yaw=5.0 * dizzy_s,
            spine_pitch=10.0 - 2.0 * dizzy_c,
            spine_roll=6.5 * dizzy_s,
            spine_yaw=-8.0 * dizzy_s,
            head_pitch=-16.0 + 6.0 * dizzy_c,                   # woozy slumped chin shaking off stars!
            head_roll=22.0 * dizzy_s,
            head_yaw=28.0 * dizzy_c,                            # classic cartoon dizzy side-to-side head shake!
            clav_lift_l=-4.0, clav_lift_r=-4.0,
            clav_fwd_l=-16.0, clav_fwd_r=-16.0,
            # Legs sprawled forward-wide on heels (toes tilted UP +44 deg, heels cleanly at Z~0.01m -> ZERO floor sink!)
            foot_l_xy=( 0.162 + 0.010 * dizzy_s, -0.325 - 0.010 * dizzy_c),
            foot_r_xy=(-0.156 + 0.010 * dizzy_s, -0.295 + 0.010 * dizzy_c),
            foot_l_z=0.030 + 0.014 * max(0.0,  dizzy_s),
            foot_r_z=0.028 + 0.014 * max(0.0, -dizzy_s),
            foot_l_pitch=46.0 + 6.0 * dizzy_s,
            foot_r_pitch=44.0 - 6.0 * dizzy_s,
            foot_l_yaw=20.0, foot_r_yaw=-20.0,
            ball_l_flat=False, ball_r_flat=False,
            # Knees bent slightly & splayed comfortably outward so seated skirt drapes naturally between/over thighs!
            knee_l_bias=Vector(( 0.24, -0.26,  0.22)),
            knee_r_bias=Vector((-0.24, -0.26,  0.22)),
            # BOTH hands braced wide & clearly visible on the concrete behind/beside hips (wrist Z=0.098m -> ZERO sink!)
            hand_l_tgt=Vector(( 0.232,  0.175, 0.098)),
            hand_r_tgt=Vector((-0.232,  0.175, 0.098)),
            hand_ground_l=1.0, hand_ground_r=1.0,
            elbow_l_off=Vector(( 0.24,  0.20,  0.08)),
            elbow_r_off=Vector((-0.24,  0.20,  0.08)),
            # Fingers aimed cleanly outward-back-horizontal so palms sit flat on asphalt (zero fingertips dipping below Z=0!)
            hand_aim_l=Vector(( 0.76,  0.62, -0.18)),
            hand_aim_r=Vector((-0.76,  0.62, -0.18)),
            palm_l=Vector((-0.14, -0.14, -0.98)),
            palm_r=Vector(( 0.14, -0.14, -0.98)),
            hand_curl_l=0.08, hand_spread_l=0.68, grip_l='brace_flat',
            hand_curl_r=0.08, hand_spread_r=0.68, grip_r='brace_flat',
            blink_l=0.55 + 0.35 * abs(dizzy_s),
            blink_r=0.55 + 0.35 * abs(dizzy_s),
            pouch_out_deg=18.0, pouch_back_deg=-12.0,
            skirt_billow=16.0, skirt_swish_yaw=6.0 * dizzy_s,
            skirt_wave_phase=w_d, skirt_wave_amp=2.6,
        )

    sprawl_start = make_dazed_sprawl(0.0)
    sprawl_end   = make_dazed_sprawl(1.0)

    # f24..f26 (u~0.73): BRISK SCRAMBLE-UP — tucks feet under hips & pushes off concrete with both hands!
    scramble_push = dict(
        proportional=True,
        pelvis_dx=0.008, pelvis_dy=0.010, pelvis_dz=-0.205,
        seat_z_target=0.235, seat_z_blend=0.45,
        pelvis_pitch=-22.0, pelvis_roll=-3.0, pelvis_yaw=6.0,
        spine_pitch=-24.0, spine_roll=3.0, spine_yaw=-6.0,
        head_pitch=24.0, head_roll=-5.0, head_yaw=2.0,
        clav_lift_l=8.0, clav_lift_r=8.0, clav_fwd_l=20.0, clav_fwd_r=20.0,
        # Feet tucked sharply back underneath hips on street ready to drive upward!
        foot_l_xy=( 0.148, -0.115),
        foot_r_xy=(-0.148,  0.075),
        foot_l_z=0.0, foot_r_z=0.018,
        foot_l_pitch=0.0, foot_r_pitch=-16.0,
        foot_l_yaw=14.0, foot_r_yaw=-14.0,
        ball_l_flat=False, ball_r_flat=True,
        knee_l_bias=Vector(( 0.24, -0.40,  0.02)),
        knee_r_bias=Vector((-0.24, -0.34, -0.06)),
        # Pushing briskly off concrete/knees to spring back up!
        hand_l_tgt=Vector(( 0.220, -0.155, 0.175)),
        hand_r_tgt=Vector((-0.220, -0.135, 0.165)),
        hand_ground_l=0.60, hand_ground_r=0.60,
        elbow_l_off=Vector(( 0.26,  0.14,  0.08)),
        elbow_r_off=Vector((-0.26,  0.14,  0.08)),
        hand_aim_l=Vector(( 0.42, -0.78, -0.46)),
        hand_aim_r=Vector((-0.42, -0.78, -0.46)),
        palm_l=Vector((-0.22, -0.24, -0.94)),
        palm_r=Vector(( 0.22, -0.24, -0.94)),
        hand_curl_l=0.14, hand_spread_l=0.62, grip_l='brace_flat',
        hand_curl_r=0.14, hand_spread_r=0.62, grip_r='brace_flat',
        blink_l=0.10, blink_r=0.10,
        pouch_out_deg=15.0, pouch_back_deg=4.0,
        skirt_billow=13.0, skirt_swish_yaw=4.0,
        skirt_wave_phase=3.2, skirt_wave_amp=3.0,
    )

    # f28..f30 (u~0.85): Rising athletic crouch springing upright!
    rise_mid = dict(
        proportional=True,
        pelvis_dx=0.0, pelvis_dy=-0.005, pelvis_dz=-0.095,
        seat_z_target=None, seat_z_blend=0.0,
        pelvis_pitch=-12.0, pelvis_roll=0.0, pelvis_yaw=2.0,
        spine_pitch=-10.0, spine_roll=0.0, spine_yaw=-2.0,
        head_pitch=14.0, head_roll=-3.0, head_yaw=0.0,
        clav_lift_l=8.0, clav_lift_r=8.0, clav_fwd_l=10.0, clav_fwd_r=10.0,
        foot_l_xy=( 0.130, -0.075),
        foot_r_xy=(-0.130,  0.060),
        foot_l_z=0.0, foot_r_z=0.0,
        foot_l_pitch=0.0, foot_r_pitch=0.0,
        foot_l_yaw=12.0, foot_r_yaw=-14.0,
        ball_l_flat=False, ball_r_flat=False,
        knee_l_bias=Vector(( 0.18, -0.40, -0.04)),
        knee_r_bias=Vector((-0.18, -0.39, -0.04)),
        hand_l_tgt=Vector(( 0.235, -0.140, 0.445)),
        hand_r_tgt=Vector((-0.235, -0.140, 0.445)),
        hand_ground_l=0.0, hand_ground_r=0.0,
        elbow_l_off=Vector(( 0.26,  0.16, -0.10)),
        elbow_r_off=Vector((-0.26,  0.16, -0.10)),
        hand_aim_l=Vector(( 0.36, -0.76, -0.54)),
        hand_aim_r=Vector((-0.36, -0.76, -0.54)),
        palm_l=Vector((-0.78, -0.26, -0.56)),
        palm_r=Vector(( 0.78, -0.26, -0.56)),
        hand_curl_l=0.28, hand_spread_l=0.45, grip_l='default',
        hand_curl_r=0.28, hand_spread_r=0.45, grip_r='default',
        blink_l=0.0, blink_r=0.0,
        pouch_out_deg=10.0, pouch_back_deg=2.0,
        skirt_billow=10.5, skirt_swish_yaw=-3.0,
        skirt_wave_phase=4.8, skirt_wave_amp=2.4,
    )

    if u < 0.11:
        # f1..f4: Shin-clip sweep! Feet kick up forward!
        s = ease_out_cubic(u / 0.11)
        return blend_pose_dicts(ready, sweep_kick, s)
    elif u < 0.20:
        # f5..f7: Drops sharply onto seat with hands planting behind on concrete!
        s = smoothstep((u - 0.11) / 0.09)
        return blend_pose_dicts(sweep_kick, sprawl_start, s)
    elif u < 0.61:
        # f8..f21: Dazed seated butt-flop / stunned sprawl on street! (Panel 6 at f14 -> u=0.3939!)
        s_phase = (u - 0.20) / 0.41
        return make_dazed_sprawl(s_phase)
    elif u < 0.75:
        # f22..f26: Brisk scramble-up tucking feet under hips & pushing off hands!
        s = smoothstep((u - 0.61) / 0.14)
        res = blend_pose_dicts(sprawl_end, scramble_push, s)
        # Keep feet lifted slightly while tucking heels back so toes/soles never scrape below Z=0.000m!
        tuck_arc = math.sin(s * math.pi)
        res["foot_l_z"] = max(res["foot_l_z"], 0.045 * tuck_arc)
        res["foot_r_z"] = max(res["foot_r_z"], 0.055 * tuck_arc)
        res["foot_l_pitch"] = lerp(46.0, 0.0, smoothstep(min(1.0, s * 1.4)))
        res["foot_r_pitch"] = lerp(44.0, -16.0, smoothstep(min(1.0, s * 1.4)))
        res["ball_r_flat"] = s > 0.72
        return res
    elif u < 0.88:
        # f27..f30: Drives up through athletic crouch!
        s = ease_out_cubic((u - 0.75) / 0.13)
        res = blend_pose_dicts(scramble_push, rise_mid, s)
        res["foot_r_pitch"] = lerp(-16.0, 0.0, smoothstep(min(1.0, s * 1.6)))
        res["foot_r_z"] = lerp(0.018, 0.0, smoothstep(s))
        res["ball_r_flat"] = s < 0.30
        return res
    else:
        # f31..f34: Springs cleanly upright to grounded standing stance (f34 flat soles!)
        s = smoothstep((u - 0.88) / 0.12)
        return blend_pose_dicts(rise_mid, ready, s)


# ---------------------------------------------------------------------------
# Clip Registries & Exportable Evaluator Getters (for Unity multi-kid exporter!)
# Tuple: (action_name, n_frames, eval_fn, is_loop, check_all_frames_grounded)
# ---------------------------------------------------------------------------
MANOY_CLIPS = [
    ("AN_C09_Manoy_Racer_Equip",       24, eval_racer_equip,       False, True),
    ("AN_C09_Manoy_Racer_HoldLoop",    48, eval_racer_hold_loop,   True,  True),
    ("AN_C09_Manoy_Racer_Launch",      30, eval_racer_launch,      False, True),
    ("AN_C09_Manoy_TayaBuff_Cast",     28, eval_taya_buff_cast,    False, True),
    ("AN_C09_Manoy_Kariling_Equip",    24, eval_kariling_equip,    False, True),
    ("AN_C09_Manoy_Kariling_HoldLoop", 48, eval_kariling_hold_loop,True,  True),
    ("AN_C09_Manoy_Kariling_PushCast", 32, eval_kariling_push_cast,False, True),
]

TARGET_CLIPS = [
    ("AN_C09_Manoy_Target_Kariling_Knockdown", 34, eval_target_kariling_knockdown, False, False),
]


def get_manoy_action_evaluators():
    """Return {action_name: (n_frames, eval_fn, is_loop)} for all 7 C09_Manoy hero skill clips."""
    return {name: (n_f, fn, loop) for name, n_f, fn, loop, _ in MANOY_CLIPS}


def get_shared_target_evaluators():
    """Return {action_name: (n_frames, eval_fn, is_loop)} for shared target clips portable to all 12 Youngstars."""
    return {name: (n_f, fn, loop) for name, n_f, fn, loop, _ in TARGET_CLIPS}


# ---------------------------------------------------------------------------
# Baking + Programmatic Self-QA Engine (Incl. Skirt-vs-Thigh & Floor Audit!)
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
    """Estimate worst radial penetration inside active skirt vertical band."""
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
    worst_pen_frame = 1
    seated_min_z = None
    max_skirt_seg_deg = 0.0
    min_skirt_clear_m = None

    sample_frames = list(range(1, n_frames + 1))   # Audit EVERY frame for airtight floor & limb QA!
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
            worst_pen_frame = f

        if params.get("seat_z_blend", 0.0) >= 0.9:
            seated_min_z = min_z if seated_min_z is None else min(seated_min_z, min_z)

        is_flat_stand = (
            params.get("seat_z_blend", 0.0) < 0.05
            and (
                (params.get("foot_l_z", 0.0) <= 0.008 and abs(params.get("foot_l_pitch", 0.0)) < 18.0)
                or (params.get("foot_r_z", 0.0) <= 0.008 and abs(params.get("foot_r_pitch", 0.0)) < 18.0)
            )
        )
        if check_all_grounded or is_flat_stand:
            standing_min_z_err = max(standing_min_z_err, abs(min_z))

    arm.location = saved_loc
    bpy.context.view_layer.update()

    skirt_str = f" | skSeg={max_skirt_seg_deg:4.1f}d" if max_skirt_seg_deg > 0.0 else ""
    if min_skirt_clear_m is not None:
        skirt_str += f" | skClr={min_skirt_clear_m*1000.0:+5.1f}mm"
    seat_str = f" | seatMinZ={seated_min_z:+.4f}m" if seated_min_z is not None else ""
    print(
        f"  [QA] {action_name:44s} | {n_frames:2d}f | sc={scale_fc} | seam={seam_max:.6f}m | "
        f"wrTw={max_wrist_twist_deg:4.1f}d | elbMax={max_elbow_angle_deg:5.1f}d | "
        f"knee=[{min_knee_bend_deg:5.1f},{max_knee_angle_deg:5.1f}]d | "
        f"sole={standing_min_z_err:.4f}m | minZ={worst_floor_pen:+.4f}m(f{worst_pen_frame}){seat_str}{skirt_str}"
    )
    assert scale_fc == 0, f"FAIL: {action_name} has {scale_fc} .scale fcurves!"
    if is_loop:
        assert seam_max < 1e-4, f"FAIL: {action_name} loop seam {seam_max:.6f}m >= 1e-4!"
    assert max_wrist_twist_deg <= 68.0, f"FAIL: {action_name} wrist twist {max_wrist_twist_deg:.1f}d > 68d!"
    assert standing_min_z_err <= 0.012, f"FAIL: {action_name} standing sole err {standing_min_z_err:.4f}m > 0.012m!"
    assert worst_floor_pen >= -0.008, f"FAIL: {action_name} floor penetration {worst_floor_pen:+.4f}m (f{worst_pen_frame}) < -0.008m!"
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
        seated_min_z=round(seated_min_z, 4) if seated_min_z is not None else None,
        max_skirt_seg_deg=round(max_skirt_seg_deg, 1),
        min_skirt_clear_mm=round(min_skirt_clear_m * 1000.0, 1) if min_skirt_clear_m is not None else None,
    )


# ---------------------------------------------------------------------------
# Stylized Showcase Props for Manoy QA Contact Sheet (COL_Props_Manoy)
# 1. Wind-Up Toy Racer w/ gleaming brass T-key (Taya Wind-Up Racer)
# 2. Classic Rubber Bicycle Kariling Tire (Kariling Tire Roll + Knockdown)
# 3. Golden Filipino Bamboo Kariling Pusher Stick (Kariling Hold & Push)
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


def build_windup_toy_racer(col_props):
    """
    Build Manoy's glossy retro street Wind-Up Toy Racer!
    Local space: bottom of tires at Z=0.000m, nose facing -Y (downrange), brass T-key sticking out right side (-X)!
    """
    mat_red    = make_principled_mat("MAT_Racer_GlossRed",    (0.92, 0.12, 0.10), roughness=0.18, metallic=0.12, coat=0.95)
    mat_yellow = make_principled_mat("MAT_Racer_SunYellow",   (0.99, 0.82, 0.08), roughness=0.22, coat=0.80)
    mat_glass  = make_principled_mat("MAT_Racer_Canopy",      (0.14, 0.62, 0.90), roughness=0.12, metallic=0.20, coat=1.00)
    mat_tire   = make_principled_mat("MAT_Racer_TireBlack",   (0.08, 0.08, 0.09), roughness=0.72)
    mat_chrome = make_principled_mat("MAT_Racer_ChromeRim",   (0.86, 0.88, 0.92), roughness=0.18, metallic=0.90)
    mat_brass  = make_principled_mat("MAT_Racer_BrassKey",    (0.95, 0.72, 0.18), roughness=0.22, metallic=0.88, coat=0.40)

    root = bpy.data.objects.new("PROP_ToyRacer_Root", None)
    root.empty_display_type = 'PLAIN_AXES'
    root.empty_display_size = 0.04
    link_exclusively(root, col_props)

    # 1. Chunky toy racer body shell (origin Z=0 at tire contact!)
    bm = bmesh.new()
    # Lower chassis wedge
    bmesh.ops.create_cube(
        bm, size=1.0,
        matrix=Matrix.Translation((0.0, 0.0, 22.0 * MM)) @ Matrix.Diagonal((66.0 * MM, RACER_LEN, 22.0 * MM, 1.0)),
    )
    # Rounded cabin dome slightly rearward
    ret_cab = bmesh.ops.create_uvsphere(
        bm, u_segments=16, v_segments=10, radius=1.0,
        matrix=Matrix.Translation((0.0, 8.0 * MM, 36.0 * MM)) @ Matrix.Diagonal((26.0 * MM, 36.0 * MM, 18.0 * MM, 1.0)),
    )
    # Rear spoiler wing!
    ret_sp = bmesh.ops.create_cube(
        bm, size=1.0,
        matrix=Matrix.Translation((0.0, 56.0 * MM, 44.0 * MM)) @ Matrix.Diagonal((68.0 * MM, 14.0 * MM, 5.0 * MM, 1.0)),
    )
    # Yellow center racing stripe along hood & roof
    ret_st = bmesh.ops.create_cube(
        bm, size=1.0,
        matrix=Matrix.Translation((0.0, -24.0 * MM, 34.0 * MM)) @ Matrix.Diagonal((16.0 * MM, 56.0 * MM, 3.0 * MM, 1.0)),
    )
    for f in bm.faces:
        f.smooth = True
        f.material_index = 0
    for v in ret_cab["verts"]:
        for f in v.link_faces:
            f.material_index = 2
    for v in ret_sp["verts"]:
        for f in v.link_faces:
            f.material_index = 1
    for v in ret_st["verts"]:
        for f in v.link_faces:
            f.material_index = 1
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me_b = bpy.data.meshes.new("SM_Prop_ToyRacer_Body")
    bm.to_mesh(me_b)
    bm.free()
    for m in (mat_red, mat_yellow, mat_glass):
        me_b.materials.append(m)
    ob_b = bpy.data.objects.new("SM_Prop_ToyRacer_Body", me_b)
    link_exclusively(ob_b, col_props)
    ob_b.parent = root

    # 2. 4 chunky black wheels + chrome hubcaps resting squarely at Z=0.000m!
    bm = bmesh.new()
    rot_y = Euler((0.0, deg(90.0), 0.0), 'XYZ').to_matrix().to_4x4()
    for sx in (-1.0, 1.0):
        for sy in (-40.0 * MM, 40.0 * MM):
            wx = sx * 35.0 * MM
            ret_w = bmesh.ops.create_cone(
                bm, cap_ends=True, cap_tris=False, segments=18,
                radius1=RACER_WHEEL_RAD, radius2=RACER_WHEEL_RAD, depth=14.0 * MM,
                matrix=Matrix.Translation((wx, sy, RACER_WHEEL_RAD)) @ rot_y,
            )
            for v in ret_w["verts"]:
                for f in v.link_faces:
                    f.material_index = 0
                    f.smooth = True
            ret_h = bmesh.ops.create_cone(
                bm, cap_ends=True, cap_tris=False, segments=14,
                radius1=8.5 * MM, radius2=8.5 * MM, depth=16.5 * MM,
                matrix=Matrix.Translation((wx, sy, RACER_WHEEL_RAD)) @ rot_y,
            )
            for v in ret_h["verts"]:
                for f in v.link_faces:
                    f.material_index = 1
                    f.smooth = True
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me_w = bpy.data.meshes.new("SM_Prop_ToyRacer_Wheels")
    bm.to_mesh(me_w)
    bm.free()
    me_w.materials.append(mat_tire)
    me_w.materials.append(mat_chrome)
    ob_w = bpy.data.objects.new("SM_Prop_ToyRacer_Wheels", me_w)
    link_exclusively(ob_w, col_props)
    ob_w.parent = root

    # 3. Prominent gleaming brass wind-up T-key sticking cleanly out the right side (-X)!
    bm = bmesh.new()
    # Key shaft along -X
    bmesh.ops.create_cone(
        bm, cap_ends=True, cap_tris=False, segments=12,
        radius1=4.8 * MM, radius2=4.8 * MM, depth=42.0 * MM,
        matrix=Matrix.Translation((-50.0 * MM, 10.0 * MM, 28.0 * MM)) @ rot_y,
    )
    # Chunky winged butterfly T-handle loops at tip of key (-X = -72mm) clearly visible for cranking!
    for sz in (-13.0 * MM, 13.0 * MM):
        bmesh.ops.create_cone(
            bm, cap_ends=True, cap_tris=False, segments=14,
            radius1=12.5 * MM, radius2=12.5 * MM, depth=7.5 * MM,
            matrix=Matrix.Translation((-72.0 * MM, 10.0 * MM, 28.0 * MM + sz)) @ rot_y,
        )
    for f in bm.faces:
        f.smooth = True
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me_k = bpy.data.meshes.new("SM_Prop_ToyRacer_BrassKey")
    bm.to_mesh(me_k)
    bm.free()
    me_k.materials.append(mat_brass)
    ob_k = bpy.data.objects.new("SM_Prop_ToyRacer_BrassKey", me_k)
    link_exclusively(ob_k, col_props)
    ob_k.parent = root

    return root


def build_kariling_props(col_props):
    """
    Build Manoy's iconic Filipino Kariling street-race props:
      1. Upright rubber bicycle tire (0.42 m diameter, rolling plane YZ, bottom contact at Z=0.000m!)
      2. Golden Filipino bamboo pusher stick (0.52 m long along local +Y, gripped near origin!)
    """
    mat_rubber = make_principled_mat("MAT_Kariling_Rubber",     (0.08, 0.08, 0.09), roughness=0.72)
    mat_stripe = make_principled_mat("MAT_Kariling_WhiteWall",  (0.92, 0.88, 0.76), roughness=0.45)
    mat_rim    = make_principled_mat("MAT_Kariling_OrangeTrim", (0.96, 0.44, 0.08), roughness=0.30, coat=0.50)
    mat_bamboo = make_principled_mat("MAT_Kariling_Bamboo",     (0.76, 0.60, 0.28), roughness=0.48)
    mat_node   = make_principled_mat("MAT_Kariling_BambooNode", (0.46, 0.34, 0.14), roughness=0.55)
    mat_grip   = make_principled_mat("MAT_Kariling_RedTape",    (0.90, 0.16, 0.14), roughness=0.40)

    # 1. Upright Kariling bicycle tire (bottom touches Z=0.000m, center at Z=KARILING_TIRE_RAD, rolls along -Y!)
    tire_root = bpy.data.objects.new("PROP_Kariling_Tire_Root", None)
    tire_root.empty_display_type = 'PLAIN_AXES'
    tire_root.empty_display_size = 0.05
    link_exclusively(tire_root, col_props)

    bm = bmesh.new()
    maj_r = KARILING_TIRE_RAD - KARILING_TIRE_TUBE
    min_r = KARILING_TIRE_TUBE
    n_maj = 36
    n_min = 14
    rings = []
    for i in range(n_maj):
        a = 2.0 * math.pi * i / n_maj
        ca, sa = math.cos(a), math.sin(a)
        ring = []
        for j in range(n_min):
            b = 2.0 * math.pi * j / n_min
            cb, sb = math.cos(b), math.sin(b)
            # Torus in YZ plane (x = tube side, y = forward/back, z = vertical centered at KARILING_TIRE_RAD!)
            rr = maj_r + min_r * cb
            x = min_r * sb * 0.92
            y = rr * ca
            z = KARILING_TIRE_RAD + rr * sa
            ring.append(bm.verts.new((x, y, z)))
        rings.append(ring)

    for i in range(n_maj):
        ni = (i + 1) % n_maj
        for j in range(n_min):
            nj = (j + 1) % n_min
            f = bm.faces.new((rings[i][j], rings[ni][j], rings[ni][nj], rings[i][nj]))
            f.smooth = True
            # Bold whitewall accent ring on sidewalls + orange racer hash accents so spin & silhouette pop!
            if j in (3, 10):
                f.material_index = 1
            elif (i % 6 == 0) and j in (0, 1, 13):
                f.material_index = 2
            else:
                f.material_index = 0

    # Chunky street tread lugs around outer circumference
    for i in range(0, n_maj, 2):
        a = 2.0 * math.pi * i / n_maj
        ca, sa = math.cos(a), math.sin(a)
        pos = Vector((0.0, (KARILING_TIRE_RAD - 2.0 * MM) * ca, KARILING_TIRE_RAD + (KARILING_TIRE_RAD - 2.0 * MM) * sa))
        rot_x = Euler((a, 0.0, 0.0), 'XYZ').to_matrix().to_4x4()
        ret_lug = bmesh.ops.create_cube(
            bm, size=1.0,
            matrix=Matrix.Translation(pos) @ rot_x @ Matrix.Diagonal((36.0 * MM, 8.0 * MM, 14.0 * MM, 1.0)),
        )
        for v in ret_lug["verts"]:
            for f in v.link_faces:
                f.material_index = 0

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me_t = bpy.data.meshes.new("SM_Prop_Kariling_Tire")
    bm.to_mesh(me_t)
    bm.free()
    for m in (mat_rubber, mat_stripe, mat_rim):
        me_t.materials.append(m)
    ob_t = bpy.data.objects.new("SM_Prop_Kariling_Tire", me_t)
    link_exclusively(ob_t, col_props)
    ob_t.parent = tire_root

    # 2. Golden Filipino bamboo Kariling pusher stick (grip at Y=0, tail -0.13m, V-fork guide tip at +0.315m!)
    stick_root = bpy.data.objects.new("PROP_Kariling_Stick_Root", None)
    stick_root.empty_display_type = 'PLAIN_AXES'
    stick_root.empty_display_size = 0.04
    link_exclusively(stick_root, col_props)

    bm = bmesh.new()
    rot_x90 = Euler((deg(-90.0), 0.0, 0.0), 'XYZ').to_matrix().to_4x4()
    # Main bamboo shaft extending from -0.13m behind grip to +0.28m ahead of grip!
    ret_sh = bmesh.ops.create_cone(
        bm, cap_ends=True, cap_tris=False, segments=14,
        radius1=KARILING_STICK_RAD, radius2=KARILING_STICK_RAD * 0.88, depth=KARILING_STICK_LEN,
        matrix=Matrix.Translation((0.0, 0.075, 0.0)) @ rot_x90,
    )
    for v in ret_sh["verts"]:
        for f in v.link_faces:
            f.material_index = 0
            f.smooth = True

    # Red athletic tape wrap right at hand grip (Y=0.0)!
    ret_gr = bmesh.ops.create_cone(
        bm, cap_ends=True, cap_tris=False, segments=14,
        radius1=KARILING_STICK_RAD * 1.15, radius2=KARILING_STICK_RAD * 1.15, depth=82.0 * MM,
        matrix=Matrix.Translation((0.0, 0.0, 0.0)) @ rot_x90,
    )
    for v in ret_gr["verts"]:
        for f in v.link_faces:
            f.material_index = 2
            f.smooth = True

    # Classic dark bamboo segment rings
    for ny in (0.09, 0.18, 0.265):
        ret_nd = bmesh.ops.create_cone(
            bm, cap_ends=True, cap_tris=False, segments=14,
            radius1=KARILING_STICK_RAD * 1.16, radius2=KARILING_STICK_RAD * 1.16, depth=11.0 * MM,
            matrix=Matrix.Translation((0.0, ny, 0.0)) @ rot_x90,
        )
        for v in ret_nd["verts"]:
            for f in v.link_faces:
                f.material_index = 1
                f.smooth = True

    # Classic forked bamboo guide V-tip cradling the outer rear rubber tread at Y=+0.315m!
    for sx in (-1.0, 1.0):
        ang = deg(sx * 26.0)
        q_pr = Euler((deg(-90.0), 0.0, ang), 'XYZ').to_matrix().to_4x4()
        ret_pr = bmesh.ops.create_cone(
            bm, cap_ends=True, cap_tris=False, segments=10,
            radius1=7.5 * MM, radius2=6.0 * MM, depth=62.0 * MM,
            matrix=Matrix.Translation((sx * 15.0 * MM, 0.295, 0.0)) @ q_pr,
        )
        for v in ret_pr["verts"]:
            for f in v.link_faces:
                f.material_index = 1
                f.smooth = True

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me_st = bpy.data.meshes.new("SM_Prop_Kariling_Stick")
    bm.to_mesh(me_st)
    bm.free()
    for m in (mat_bamboo, mat_node, mat_grip):
        me_st.materials.append(m)
    ob_st = bpy.data.objects.new("SM_Prop_Kariling_Stick", me_st)
    link_exclusively(ob_st, col_props)
    ob_st.parent = stick_root

    return tire_root, stick_root


def set_hierarchy_visible(root_obj, visible):
    if root_obj is None:
        return
    root_obj.hide_viewport = not visible
    root_obj.hide_render = not visible
    for ch in root_obj.children:
        set_hierarchy_visible(ch, visible)


def place_racer_in_hand(racer_root, arm, mode="windup"):
    if mode == "windup":
        # Seated squarely atop Manoy's cupped left palm with gleaming brass T-key right in his pinching right fingers!
        pb_l = arm.pose.bones["hand_l"]
        ml = arm.matrix_world @ pb_l.matrix
        p_l = ml.translation + ml.to_3x3().col[1].normalized() * 0.046
        racer_root.location = p_l + Vector((-0.026, -0.012, 0.008))
        racer_root.rotation_euler = Euler((deg(6.0), deg(-8.0), deg(-18.0)), 'XYZ')
    elif mode == "launch":
        # Planted squarely on the street at Z=0.000m RIGHT OFF Manoy's flick-releasing right fingertips!
        pb_r = arm.pose.bones["hand_r"]
        mr = arm.matrix_world @ pb_r.matrix
        p_r = mr.translation + mr.to_3x3().col[1].normalized() * 0.072
        racer_root.location = Vector((p_r.x, p_r.y - 0.052, 0.0))
        racer_root.rotation_euler = Euler((0.0, 0.0, 0.0), 'XYZ')


def place_kariling_hold(tire_root, stick_root, arm):
    # Upright tire resting squarely on concrete at Z=0.000m right under Manoy's steadying left palm (right side of body)!
    pb_l = arm.pose.bones["hand_l"]
    ml = arm.matrix_world @ pb_l.matrix
    p_l = ml.translation + ml.to_3x3().col[1].normalized() * 0.044
    tire_pos = Vector((p_l.x - 0.028, p_l.y - 0.022, 0.0))
    tire_root.location = tire_pos
    tire_root.rotation_euler = Euler((0.0, 0.0, deg(-4.0)), 'XYZ')

    # Bamboo stick held in right hand: aim forked V-tip cleanly onto TOP-BACK rubber tread (~10:30 o'clock!)
    pb_r = arm.pose.bones["hand_r"]
    mr = arm.matrix_world @ pb_r.matrix
    hand_r_p = mr.translation + mr.to_3x3().col[1].normalized() * 0.024
    # Authentic Kariling top-back rubber tread contact (~45 deg above tire equator on +Y rear side!)
    target_tread = Vector((tire_pos.x, tire_pos.y + KARILING_TIRE_RAD * 0.72, KARILING_TIRE_RAD * 1.70))
    vec = target_tread - hand_r_p
    aim_v = vec.normalized()
    q_st = Vector((0.0, 1.0, 0.0)).rotation_difference(aim_v)
    # Anchor forked V-tip cleanly against top-back tread while keeping shaft passing directly through right fist!
    stick_root.location = target_tread - aim_v * KARILING_STICK_TIP
    stick_root.rotation_euler = q_st.to_euler()


def place_kariling_shove(tire_root, stick_root, arm):
    # Bamboo stick thrust forcefully forward across TOP-BACK tread in right fist; tire rocketing forward!
    pb_r = arm.pose.bones["hand_r"]
    mr = arm.matrix_world @ pb_r.matrix
    hand_r_p = mr.translation + mr.to_3x3().col[1].normalized() * 0.024
    aim_v = Vector((0.04, -0.95, -0.30)).normalized()
    q_st = Vector((0.0, 1.0, 0.0)).rotation_difference(aim_v)
    stick_root.location = hand_r_p
    stick_root.rotation_euler = q_st.to_euler()

    # Fork tip world position -> place launching tire's TOP-BACK tread cleanly breaking ahead of V-fork tip!
    fork_tip_w = hand_r_p + aim_v * KARILING_STICK_TIP
    tire_pos = Vector((fork_tip_w.x, fork_tip_w.y - KARILING_TIRE_RAD * 0.76 - 0.055, 0.0))
    tire_root.location = tire_pos
    tire_root.rotation_euler = Euler((0.0, 0.0, 0.0), 'XYZ')


def place_kariling_knockdown_tire(tire_root, wit_arm):
    # Rolling Kariling tire zooming past the knocked-down witness's shins with clean separation from feet!
    tire_root.location = Vector((WITNESS_STAGE_X - 0.50, -0.40, 0.0))
    tire_root.rotation_euler = Euler((0.0, 0.0, deg(16.0)), 'XYZ')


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
    "'": ["00100","00100","01000","00000","00000","00000","00000"],
    ' ': ["00000","00000","00000","00000","00000","00000","00000"],
}


def draw_label_bar(img_rgba, text, scale=2):
    """Overlay crisp dark header banner + bold white label text onto a bottom-up float32 RGBA panel."""
    h, w, _ = img_rgba.shape
    bar_h = 38
    bg = np.array([0.07, 0.09, 0.14, 1.0], dtype=np.float32)
    img_rgba[h - bar_h:h, :, :3] = img_rgba[h - bar_h:h, :, :3] * 0.22 + bg[:3] * 0.78
    img_rgba[h - bar_h:h, :, 3] = 1.0
    # Signature Manoy street-racer orange-gold accent border at bottom of header bar!
    img_rgba[h - bar_h:h - bar_h + 2, :, :3] = np.array([0.98, 0.56, 0.12], dtype=np.float32)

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


def append_oriang_witness(col_target):
    """Append skirted witness C05_Oriang (3-seg skirt + bag) at X = WITNESS_STAGE_X for Panel 6 visual QA!"""
    want = {
        "C05_Oriang_Armature", "C05_Oriang_LOD0",
        "SM_WaistRope_C05_Oriang_LOD0", "SOCKET_AmmoPouch_R", "SM_Prop_AmmoPouch_LOD0",
    }
    before = set(bpy.data.objects)
    with bpy.data.libraries.load(ORIANG_BLEND, link=False) as (data_from, data_to):
        data_to.objects = [n for n in data_from.objects if n in want]
    new_objs = [o for o in bpy.data.objects if o not in before]
    for o in new_objs:
        link_exclusively(o, col_target)
        o.hide_viewport = False
        o.hide_render = False
    o_arm = next(o for o in new_objs if o.type == 'ARMATURE' and "C05_Oriang" in o.name)
    o_mesh = next(o for o in new_objs if o.type == 'MESH' and "C05_Oriang_LOD0" in o.name)
    o_arm.location = Vector((WITNESS_STAGE_X, 0.0, 0.0))
    o_arm.rotation_euler = Euler((0.0, 0.0, 0.0), 'XYZ')
    bpy.context.view_layer.update()
    return o_arm, o_mesh, new_objs


def render_qa_contact_sheet(manoy_arm, manoy_mesh, props_dict, out_png=QA_BRAIN_PNG):
    """Render sunlit 2x3 EEVEE QA contact sheet covering all 6 required hero & target frames."""
    col_stage = get_or_create_collection("COL_Stage_Lighting")
    col_wit   = get_or_create_collection("COL_Witness_Temp")
    wit_arm, wit_mesh, wit_objs = append_oriang_witness(col_wit)

    cam_data = bpy.data.cameras.new("CAM_Manoy_QA")
    cam_data.lens = 50.0
    cam_obj = bpy.data.objects.new("CAM_Manoy_QA", cam_data)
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

    racer_root = props_dict["racer"]
    tire_root  = props_dict["tire"]
    stick_root = props_dict["stick"]
    slingshot_root = bpy.data.objects.get("SOCKET_Slingshot_L")

    # Bake temporary knockdown action onto witness C05_Oriang so depsgraph renders exact f14 pose cleanly!
    wit_bones = sorted(b.name for b in wit_arm.data.bones)
    tmp_wit_act = bake_canonical_action(wit_arm, wit_mesh, "_TMP_WITNESS_KD", 34, eval_target_kariling_knockdown, wit_bones)
    wit_arm.animation_data.action = tmp_wit_act

    # 6 required QA panels: (label, action_name, frame, cam_loc, cam_tgt, mode)
    panels = [
        ("1. Racer Equip/Windup (f14)",     "AN_C09_Manoy_Racer_Equip",       14, (-0.84, -1.78, 0.76), ( 0.00, -0.06, 0.50), "racer_windup"),
        ("2. Racer Crouch Launch (f14)",    "AN_C09_Manoy_Racer_Launch",      14, (-1.42, -1.52, 0.56), (-0.02, -0.20, 0.34), "racer_launch"),
        ("3. TayaBuff You're It Point (f14)","AN_C09_Manoy_TayaBuff_Cast",    14, ( 1.44, -1.66, 0.78), ( 0.00, -0.10, 0.52), "taya_buff"),
        ("4. Kariling HoldLoop (f12)",      "AN_C09_Manoy_Kariling_HoldLoop", 12, (-1.52, -1.58, 0.72), (-0.06, -0.12, 0.44), "kariling_hold"),
        ("5. Kariling Stick Shove (f14)",   "AN_C09_Manoy_Kariling_PushCast", 14, (-2.14, -1.52, 0.74), (-0.04, -0.34, 0.40), "kariling_shove"),
        ("6. Target Kariling Knockdown (f14)","AN_C09_Manoy_Target_Kariling_Knockdown", 14,
         (WITNESS_STAGE_X + 1.08, -1.88, 0.74), (WITNESS_STAGE_X - 0.08, -0.06, 0.34), "target_kd"),
    ]

    tmp_dir = tempfile.mkdtemp(prefix="manoy_qa_")
    rendered_arrays = []

    lod_hide = (
        "C09_Manoy_LOD1", "C09_Manoy_LOD2",
        "SM_WaistRope_C09_Manoy_LOD1", "SM_WaistRope_C09_Manoy_LOD2",
        "SM_Prop_AmmoPouch_LOD1", "SM_Prop_AmmoPouch_LOD2",
        "SM_Prop_Slingshot_LOD1", "SM_Prop_Slingshot_LOD2",
    )

    for idx, (label, act_name, frame, cam_loc, cam_tgt, mode) in enumerate(panels):
        for p_obj in (racer_root, tire_root, stick_root):
            set_hierarchy_visible(p_obj, False)

        is_target = (mode == "target_kd")
        for o in wit_objs:
            o.hide_viewport = not is_target
            o.hide_render = not is_target
        set_hierarchy_visible(manoy_arm, not is_target)
        # Hide slingshot except during TayaBuff_Cast!
        if slingshot_root is not None:
            set_hierarchy_visible(slingshot_root, (mode == "taya_buff"))
        for lod_n in lod_hide:
            ob_l = bpy.data.objects.get(lod_n)
            if ob_l:
                ob_l.hide_viewport = True
                ob_l.hide_render = True

        if is_target:
            wit_arm.animation_data.action = tmp_wit_act
            sk_w = bpy.data.actions.get("SK__TMP_WITNESS_KD")
            if sk_w and wit_mesh.data.shape_keys and wit_mesh.data.shape_keys.animation_data:
                wit_mesh.data.shape_keys.animation_data.action = sk_w
            sc.frame_set(frame)
            bpy.context.view_layer.update()
            place_kariling_knockdown_tire(tire_root, wit_arm)
            set_hierarchy_visible(tire_root, True)
        else:
            manoy_arm.animation_data.action = bpy.data.actions[act_name]
            sk_act = bpy.data.actions.get(f"SK_{act_name}")
            if sk_act and manoy_mesh.data.shape_keys and manoy_mesh.data.shape_keys.animation_data:
                manoy_mesh.data.shape_keys.animation_data.action = sk_act
            sc.frame_set(frame)
            bpy.context.view_layer.update()

            if mode == "racer_windup":
                place_racer_in_hand(racer_root, manoy_arm, mode="windup")
                set_hierarchy_visible(racer_root, True)
            elif mode == "racer_launch":
                place_racer_in_hand(racer_root, manoy_arm, mode="launch")
                set_hierarchy_visible(racer_root, True)
            elif mode == "kariling_hold":
                place_kariling_hold(tire_root, stick_root, manoy_arm)
                set_hierarchy_visible(tire_root, True)
                set_hierarchy_visible(stick_root, True)
            elif mode == "kariling_shove":
                place_kariling_shove(tire_root, stick_root, manoy_arm)
                set_hierarchy_visible(tire_root, True)
                set_hierarchy_visible(stick_root, True)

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

    # Restore Manoy visibility cleanly
    set_hierarchy_visible(manoy_arm, True)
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
    im_s = bpy.data.images.new("Manoy_QA_Sheet", cols * pw, rows * ph, alpha=True)
    im_s.pixels.foreach_set(sheet.ravel())
    im_s.filepath_raw = out_png
    im_s.file_format = 'PNG'
    im_s.save()
    bpy.data.images.remove(im_s)
    if os.path.abspath(out_png) != os.path.abspath(QA_LOCAL_PNG):
        os.makedirs(os.path.dirname(QA_LOCAL_PNG), exist_ok=True)
        shutil.copy2(out_png, QA_LOCAL_PNG)
    print(f"[QA SHEET] Rendered 2x3 sunlit EEVEE contact sheet -> {out_png} ({cols*pw}x{rows*ph})")

    # Clean up temporary witness objects & actions so C09_Manoy_AllSkills_Animations.blend stays 100% pure Manoy!
    for act_rm in ("_TMP_WITNESS_KD", "SK__TMP_WITNESS_KD"):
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
    """Verify AN_C09_Manoy_Target_Kariling_Knockdown across extreme body & skirt rigs (12-kid portability!)."""
    print("\n--- Cross-Checking Shared Target Kariling_Knockdown Portability (Jopay, Oriang, Kikay, Manoy, Paeng) ---")
    test_rigs = [
        ("C04_Jopay",  JOPAY_BLEND),   # Shortest legs & arms (useLg=0.357m, armL=0.227m)
        ("C05_Oriang", ORIANG_BLEND),  # Tallest legs (useLg=0.465m) + 25-bone 3-seg skirt + bag
        ("C07_Kikay",  KIKAY_BLEND),   # 98-bone 2-seg pleated skirt + tallest shoulders
        ("C09_Manoy",  MANOY_BLEND),   # Hero rig (81 canonical bones)
        ("C06_Paeng",  PAENG_BLEND),   # Boy witness rig (81 canonical bones, low pelvis verts)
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
    print("\n===============================================================================")
    print("  C09_MANOY (SEEKER — WIND-UP RACER / YOU'RE IT BUFF / KARILING) 8-CLIP SUITE")
    print("===============================================================================")

    # 1. Cross-check shared target clip across 5 Youngstar rigs FIRST
    portability_reports = cross_check_shared_target_rigs()

    # 2. Open C09_Manoy.blend cleanly
    bpy.ops.wm.open_mainfile(filepath=MANOY_BLEND)
    bpy.context.scene.render.fps = FPS
    bpy.context.scene.render.fps_base = 1.0

    manoy_arm = bpy.data.objects["C09_Manoy_Armature"]
    manoy_mesh = bpy.data.objects["C09_Manoy_LOD0"]
    manoy_bones = sorted(b.name for b in manoy_arm.data.bones)
    print(f"\n[RIG] C09_Manoy_Armature loaded: {len(manoy_bones)} canonical bones")
    assert len(manoy_bones) == 81, f"Expected 81 canonical bones on C09_Manoy_Armature, got {len(manoy_bones)}"

    # Hide LOD1/LOD2 copies from showcase viewport clutter (keep SM_Prop_Slingshot_LOD0 for TayaBuff showcase!)
    for lod_name in (
        "C09_Manoy_LOD1", "C09_Manoy_LOD2",
        "SM_WaistRope_C09_Manoy_LOD1", "SM_WaistRope_C09_Manoy_LOD2",
        "SM_Prop_AmmoPouch_LOD1", "SM_Prop_AmmoPouch_LOD2",
        "SM_Prop_Slingshot_LOD1", "SM_Prop_Slingshot_LOD2",
    ):
        ob = bpy.data.objects.get(lod_name)
        if ob:
            ob.hide_viewport = True
            ob.hide_render = True

    col_props = get_or_create_collection("COL_Props_Manoy")
    tire_root, stick_root = build_kariling_props(col_props)
    props_dict = {
        "racer": build_windup_toy_racer(col_props),
        "tire":  tire_root,
        "stick": stick_root,
    }
    setup_studio_stage_and_lighting()

    # 3. Bake & audit all 7 Manoy Hero Clips + 1 Shared Target Clip onto C09_Manoy_Armature (81 bones!)
    print("\n--- Baking & Auditing 7 C09_Manoy Hero Clips + 1 Shared Target Clip (81 bones) ---")
    qa_reports = []
    for name, n_frames, fn, is_loop, grounded in MANOY_CLIPS + TARGET_CLIPS:
        bake_canonical_action(manoy_arm, manoy_mesh, name, n_frames, fn, manoy_bones)
        qa_reports.append(audit_action(manoy_arm, manoy_mesh, name, n_frames, is_loop, grounded, manoy_bones, fn))

    # 4. Render 2x3 sunlit EEVEE QA contact sheet
    qa_png = None
    if render_qa:
        qa_png = render_qa_contact_sheet(manoy_arm, manoy_mesh, props_dict, out_png=out_qa_png)

    # 5. Leave saved showcase blend cleanly posed at Kariling_HoldLoop frame 12 (iconic street-racer silhouette!)
    manoy_arm.animation_data.action = bpy.data.actions["AN_C09_Manoy_Kariling_HoldLoop"]
    bpy.context.scene.frame_start = 1
    bpy.context.scene.frame_end = 48
    bpy.context.scene.frame_set(12)
    bpy.context.view_layer.update()

    place_kariling_hold(props_dict["tire"], props_dict["stick"], manoy_arm)
    set_hierarchy_visible(props_dict["tire"], True)
    set_hierarchy_visible(props_dict["stick"], True)
    set_hierarchy_visible(props_dict["racer"], False)
    ss_root = bpy.data.objects.get("SOCKET_Slingshot_L")
    if ss_root is not None:
        set_hierarchy_visible(ss_root, False)

    os.makedirs(os.path.dirname(OUT_BLEND), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
    print(f"\n[SUCCESS] Saved {OUT_BLEND} with ALL 8 clips (0 .scale fcurves, ALL QA PASSED)!")
    return {
        "blend": OUT_BLEND,
        "qa_png": qa_png,
        "clips": len(qa_reports),
        "qa": qa_reports,
        "portability": portability_reports,
    }


def render_from_saved_blend(blend_path=OUT_BLEND, out_qa_png=QA_BRAIN_PNG):
    """Open already-baked C09_Manoy_AllSkills_Animations.blend and render only the 2x3 sunlit EEVEE QA sheet."""
    bpy.ops.wm.open_mainfile(filepath=blend_path)
    manoy_arm  = bpy.data.objects["C09_Manoy_Armature"]
    manoy_mesh = bpy.data.objects["C09_Manoy_LOD0"]
    props_dict = {
        "racer": bpy.data.objects["PROP_ToyRacer_Root"],
        "tire":  bpy.data.objects["PROP_Kariling_Tire_Root"],
        "stick": bpy.data.objects["PROP_Kariling_Stick_Root"],
    }
    return render_qa_contact_sheet(manoy_arm, manoy_mesh, props_dict, out_png=out_qa_png)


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
