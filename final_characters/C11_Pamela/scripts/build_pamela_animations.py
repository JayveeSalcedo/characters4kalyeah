"""
Hero #8: C11_Pamela (Controller — Holens Marble Spill / Patintero Line Guard / Bangkang Papel Swan Boat)
Complete 10-Clip Game-Ready Animation Suite
Blender 5.3.0 | 30 fps | Canonical 81-Bone + Twin 4-Seg Pigtails + Skirt/Hair/Pouch-Safe Auto-IK Engine | ZERO .scale fcurves

Clips baked onto C11_Pamela_Armature (91 bones: 81 canonical + twin 4-seg pigtails pigtail_l/r_root + 01..04 + pouch_swing,
0.991 m tall, saved in C11_Pamela_AllSkills_Animations.blend):

  Skill 1 — Holens Marble Spill (Glistening Cat's-Eye Glass Marbles):
    1. AN_C11_Pamela_Holens_Equip           (1..22) : Scoops a glistening handful of cat's-eye holens from waist pouch, cradles proudly in cupped right palm w/ clever head tilt
    2. AN_C11_Pamela_Holens_HoldLoop        (1..48) : SEAMLESS LOOP — Poised tactical scatter stance, cupped right palm rattling/juggling marbles at chest height, lively bouncing pigtails
    3. AN_C11_Pamela_Holens_SpillCast       (1..28) : Crisp wide underhand marble-fanning scatter toss, graceful wrist follow-through, smooth recovery

  Skill 2 — Patintero Line Guard (Street-Chalk Ambush Line):
    4. AN_C11_Pamela_Patintero_Equip        (1..22) : Draws street-chalk stick gracefully up w/ right fingers while left arm measures out the Patintero guard line horizontally
    5. AN_C11_Pamela_Patintero_HoldLoop     (1..48) : SEAMLESS LOOP — Focused street-strategist stance leaning slightly forward, chalk poised ready to trace, left hand sighting corridor edge
    6. AN_C11_Pamela_Patintero_DrawCast     (1..32) : Nimble gymnast-like low lunge sweeping right chalk hand left-to-right across asphalt (zero knee/thigh clip!), rising crisply upright

  Skill 3 — Bangkang Papel Swan Boat (Origami Paper Swan Boat):
    7. AN_C11_Pamela_Boat_Equip             (1..22) : Holds freshly folded origami paper swan boat gently w/ both palms, delicately smoothing its folded swan wing-tips
    8. AN_C11_Pamela_Boat_Launch            (1..28) : Bends smoothly into attentive crouch setting origami swan boat delicately onto street (zero thigh/arm clip!) & gives gentle guiding push
    9. AN_C11_Pamela_Boat_SteerLoop         (1..48) : SEAMLESS LOOP — Attentive crouched focus pose steering remote Bangkang Papel swan boat, both hands cupping/guiding forward, subtle pigtail sway

  1 Shared Target Clip (proportion-adaptive across ALL 12 canonical Youngstars, skirt/cape/hair/pigtail/pouch safe!):
   10. AN_C11_Pamela_Target_Holens_Trip     (1..22) : Snappy 0.73 s comedic marble slip-trip! Right foot shoots forward-up off glass marbles, torso pitches back & arms windmill high overhead,
                                                      awkward mid-stumble hop catching balance on back foot, frantic heel-catch & stomp back to flat grounded stance!

Exporter & Reusable Engine API:
  Exposes `get_pamela_action_evaluators()`, `get_shared_target_evaluators()`,
  `eval_target_holens_trip`, `bake_canonical_action`, `pose_pamela_pigtails`,
  `solve_limb_ik` (`solve_2bone_ik_auto`), `aim_bone_world` (`aim_bone_world_y`),
  `ground_feet_flat`, `zero_scale_fcurves` (`strip_scale_fcurves`),
  `apply_kid_pose`, `PAMELA_CLIPS`, and `TARGET_CLIPS`.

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
PAMELA_BLEND = os.path.join(CHARS_ROOT, "C11_Pamela", "C11_Pamela.blend")
MANOY_BLEND  = os.path.join(CHARS_ROOT, "C09_Manoy",  "C09_Manoy.blend")
PAENG_BLEND  = os.path.join(CHARS_ROOT, "C06_Paeng",  "C06_Paeng.blend")
ORIANG_BLEND = os.path.join(CHARS_ROOT, "C05_Oriang", "C05_Oriang.blend")
JOPAY_BLEND  = os.path.join(CHARS_ROOT, "C04_Jopay",  "C04_Jopay.blend")
KIKAY_BLEND  = os.path.join(CHARS_ROOT, "C07_Kikay",  "C07_Kikay.blend")
TERE_BLEND   = os.path.join(CHARS_ROOT, "C10_Tere",   "C10_Tere.blend")

OUT_BLEND    = os.path.join(CHARS_ROOT, "C11_Pamela", "C11_Pamela_AllSkills_Animations.blend")
QA_LOCAL_PNG = os.path.join(CHARS_ROOT, "C11_Pamela", "pamela_animations_qa.png")
QA_BRAIN_PNG = "/Users/virgiliosalcedo/.gemini/antigravity/brain/1c81d245-8a3b-4b48-b73e-57ee6e51b159/pamela_animations_qa.png"

WITNESS_STAGE_X = 2.60   # Witness stage X for Panel 6 (C09_Manoy — Target Holens Marble Slip-Trip)

# Reference rig proportions (C03_Inggo) for proportion-adaptive shared target clips across all 12 kids
REF_PEL_Z     = 0.4666
REF_SH_Z      = 0.6735
REF_FT_Z      = 0.0566
REF_USABLE_LG = REF_PEL_Z - REF_FT_Z   # 0.4100 m
REF_ARM_LEN   = 0.2463

# Calibrated Pamela prop dimensions (1 Blender unit = 1 metre)
HOLENS_MARBLE_RAD = 12.0 * MM   # 24 mm diameter bright glass cat's-eye holens (stylized TPS readable!)
CHALK_STICK_LEN   = 118.0 * MM  # 118 mm Filipino street-chalk stick reaching cleanly to asphalt
CHALK_STICK_RAD   = 8.5 * MM
BOAT_LEN          = 185.0 * MM  # 185 mm origami Bangkang Papel swan boat length
BOAT_WID          = 106.0 * MM  # 106 mm hull width
BOAT_HGT          = 112.0 * MM  # 112 mm tall arching origami swan head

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
# Reused directly from build_tere_animations.py + C11_Pamela Twin Pigtail Physics!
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


# ---------------------------------------------------------------------------
# Expressive Strategist Finger Posing (Holens / Patintero Chalk / Swan Boat / Slip-Trip)
# ---------------------------------------------------------------------------
def pose_fingers(arm, side, curl=0.35, spread=0.30, grip_style='default'):
    sign = -1.0 if side == 'l' else 1.0
    if grip_style == 'holens_cup':
        # Graceful wide-open upturned cupped palm proudly displaying glistening cat's-eye holens marbles!
        per_finger = [0.16, 0.20, 0.24, 0.18]
        splay_mult = 0.26
    elif grip_style == 'holens_scoop':
        # Nimble scooping fingertips reaching into waist pouch!
        per_finger = [0.56, 0.62, 0.68, 0.60]
        splay_mult = 0.16
    elif grip_style == 'holens_fan':
        # Crisp wide-open marble-fanning scatter release!
        per_finger = [0.02, 0.04, 0.06, 0.04]
        splay_mult = 0.98
    elif grip_style == 'chalk_pinch':
        # Refined poised tripod street-chalk hold (index & middle guiding stick, ring/pinky curled gracefully!)
        per_finger = [0.46, 0.52, 0.78, 0.80]
        splay_mult = 0.18
    elif grip_style == 'patintero_measure':
        # Clean straight horizontal strategist palm measuring out the Patintero guard corridor!
        per_finger = [0.04, 0.06, 0.08, 0.10]
        splay_mult = 0.14
    elif grip_style == 'boat_cradle':
        # Soft tender cradling fingers holding fragile folded origami Bangkang Papel swan boat!
        per_finger = [0.18, 0.22, 0.26, 0.24]
        splay_mult = 0.28
    elif grip_style == 'boat_smooth':
        # Delicate thumb-and-index smoothing origami swan wing-tips!
        per_finger = [0.44, 0.28, 0.38, 0.32]
        splay_mult = 0.36
    elif grip_style == 'boat_steer':
        # Gentle guiding cupped hands steering remote paper boat down a rain gutter!
        per_finger = [0.16, 0.20, 0.24, 0.20]
        splay_mult = 0.42
    elif grip_style == 'panic_splay':
        # Wide comedic flailing open fingers during marble slip-trip windmill!
        per_finger = [-0.04, 0.00, 0.04, 0.02]
        splay_mult = 1.00
    elif grip_style == 'open':
        per_finger = [0.04, 0.06, 0.08, 0.10]
        splay_mult = 0.90
    elif grip_style == 'grace':
        per_finger = [0.08, 0.16, 0.22, 0.12]
        splay_mult = 0.62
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

    if grip_style == 'chalk_pinch':
        thumb_spec = [("01", sign * 36.0, -sign * 18.0), ("02", sign * 34.0, 0.0), ("03", sign * 22.0, 0.0)]
    elif grip_style in ('holens_cup', 'boat_cradle', 'boat_steer'):
        thumb_spec = [("01", sign * 16.0, -sign * 20.0), ("02", sign * 14.0, 0.0), ("03", sign * 10.0, 0.0)]
    elif grip_style == 'boat_smooth':
        thumb_spec = [("01", sign * 30.0, -sign * 14.0), ("02", sign * 32.0, 0.0), ("03", sign * 20.0, 0.0)]
    elif grip_style in ('holens_fan', 'panic_splay', 'open'):
        thumb_spec = [("01", sign * 2.0, -sign * 24.0), ("02", sign * 2.0, 0.0), ("03", 0.0, 0.0)]
    elif grip_style == 'patintero_measure':
        thumb_spec = [("01", sign * 6.0, -sign * 12.0), ("02", sign * 4.0, 0.0), ("03", 0.0, 0.0)]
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
# CRITICAL TWIN PIGTAIL SECONDARY MOTION ENGINE FOR C11_PAMELA
# Drives left & right 4-segment pigtails (pigtail_l/r_root + 01..04) with playful
# spring bounce, inertial swing & ZERO neck/shoulder/chest/arm clipping!
# ---------------------------------------------------------------------------
def pose_pamela_pigtails(
    arm,
    head_pitch=0.0,
    head_yaw=0.0,
    sway_x=0.0,
    bounce=0.0,
    head_roll=0.0,
    spine_pitch=0.0,
    pelvis_pitch=0.0,
    sway_y=0.0,
    wave_phase=0.0,
    wave_amp=0.0,
):
    """
    Playful, collision-safe twin 4-segment pigtail secondary-motion solver for C11_Pamela
    (`pigtail_l_root`, `pigtail_l_01..04`, `pigtail_r_root`, `pigtail_r_01..04`).
    No-ops cleanly on rigs without pigtails so shared target clips run identically across all 12 kids!

    Args:
      arm        : C11_Pamela_Armature (or any Youngstar armature)
      head_pitch : Head pitch in degrees (neg = looking down, pos = chin up)
      head_yaw   : Head yaw in degrees (pos = looking left +X, neg = looking right -X)
      sway_x     : Lateral inertial whip/swing (-1..+1, +sway pushes pigtails toward torso left +X)
      bounce     : Playful vertical spring bounce (-1..+1, +bounce flares pigtails cheerfully up & out!)
    """
    if "pigtail_l_root" not in arm.pose.bones or "pigtail_r_root" not in arm.pose.bones:
        return

    bpy.context.view_layer.update()

    # Build torso upper-back world reference frame from spine_05
    pb_sp5 = arm.pose.bones.get("spine_05")
    if pb_sp5 is not None:
        sp5_w = (arm.matrix_world @ pb_sp5.matrix).to_3x3().normalized()
        sp5_rest = (arm.matrix_world @ pb_sp5.bone.matrix_local).to_3x3().normalized()
        torso_delta = sp5_w @ sp5_rest.inverted()
    else:
        torso_delta = arm.matrix_world.to_3x3().normalized()

    torso_back = (torso_delta @ Vector((0.0,  1.0, 0.0))).normalized()   # +Y is character's BACK
    torso_left = (torso_delta @ Vector((1.0,  0.0, 0.0))).normalized()   # +X is character's LEFT
    torso_up   = (torso_delta @ Vector((0.0,  0.0, 1.0))).normalized()   # +Z is character's UP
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

    # 1. Build live world-space collision spheres for head, neck, torso, clavicles, and arms!
    #    Guarantees ZERO pigtail clipping into neck, shoulders, bead necklace, swan shirt, or raised arms!
    colliders = []
    if pb_head is not None:
        p_hd = arm.matrix_world @ pb_head.head
        colliders.append((p_hd + head_delta @ Vector((0.0, -0.004, 0.082)), 0.090, 0.0))
    for bname, rad, back_off in (
        ("neck_02",  0.056, 0.004),
        ("neck_01",  0.064, 0.008),
        ("spine_05", 0.090, 0.012),
        ("spine_04", 0.092, 0.010),
        ("spine_03", 0.086, 0.008),
        ("spine_02", 0.080, 0.006),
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

    # 2. Pose both twin pigtails independently (Left: s_sign=+1, Right: s_sign=-1)
    seg_specs = (
        # (seg, out_base, back_base, grav_w, sway_w, bounce_out, bounce_up, max_deg)
        ("01", 0.54, 0.44, 0.64, 0.24, 0.24, 0.22, 34.0),
        ("02", 0.16, 0.26, 0.80, 0.54, 0.20, 0.16, 34.0),
        ("03", 0.04, 0.16, 0.90, 0.86, 0.18, 0.10, 36.0),
        ("04", 0.00, 0.14, 0.95, 1.16, 0.16, 0.08, 38.0),
    )

    for side, s_sign, phase_off in (('l', 1.0, 0.0), ('r', -1.0, 0.65)):
        # Subtle spring on zero-weight root pivot so scrunchie stays rock-solid on head!
        pb_root = arm.pose.bones[f"pigtail_{side}_root"]
        root_lift_deg = clamp(b_clamped * 7.5 + fwd_bow * 0.10 + look_dn * 0.10, -7.0, 12.0)
        root_back_deg = clamp(3.0 + look_up * 0.16 + sway_y * 6.0, -5.0, 11.0)
        # Rotate root slightly outward/up around head_back, and slightly back around torso_left
        q_rt = (
            Quaternion(head_back, deg(-s_sign * root_lift_deg))
            @ Quaternion(torso_left, deg(root_back_deg))
        )
        apply_bone_world_delta_rot(arm, pb_root, q_rt)
        bpy.context.view_layer.update()

        # When head yaws toward this side (e.g. head_yaw > 0 turns left pigtail backward, right pigtail forward),
        # give extra back-and-out clearance to the forward-rotated pigtail so it clears the shoulder & bead necklace!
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

            # Playful outward fan + inertial swing + vertical spring kick + safe back drape during crouches!
            out_dir = (torso_left * 0.65 + head_left * 0.35).normalized()
            back_boost = (
                back_base
                + 0.005 * fwd_bow
                + 0.004 * look_up
                + 0.004 * look_dn
                + 0.28 * yaw_fwd_side
                + sway_y * sw_w * 0.42
                + ripple * 0.10
            )
            out_boost = (
                s_sign * (out_base + b_clamped * b_out + 0.14 * yaw_fwd_side + 0.0022 * fwd_bow)
                + sway_x * sw_w * 0.44
                + ripple * 0.12
            )
            up_boost = b_clamped * b_up + max(0.0, sway_y) * sw_w * 0.14

            want_dir = (
                grav_dir
                + torso_back * back_boost
                + out_dir * out_boost
                + torso_up * up_boost
            ).normalized()

            # 4-iteration live world-space sphere collision avoidance (ZERO shoulder/neck/chest/arm clip!)
            for _ in range(4):
                p_mid  = p_head + want_dir * (seg_len * 0.55)
                p_tail = p_head + want_dir * seg_len
                push = Vector((0.0, 0.0, 0.0))

                # Keep lower pigtail segments behind/beside upper torso plane cleanly!
                if seg_idx >= 1:
                    t_sp = clamp((sp5_pos.z + 0.08 - p_tail.z) / 0.24, 0.0, 1.0)
                    sp_ref = lerp_vec(sp5_pos, sp2_pos, t_sp)
                    rel_sp = p_tail - sp_ref
                    back_depth = rel_sp.dot(torso_back)
                    lat_dist = abs(rel_sp.dot(torso_left))
                    # Allow pigtails to hang slightly beside shoulders if well outside lat_dist > 0.135m,
                    # otherwise push cleanly behind torso_back!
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


# ---------------------------------------------------------------------------
# Tere Long-Hair Drape (preserved for 12-kid Target_Holens_Trip portability on C10_Tere!)
# ---------------------------------------------------------------------------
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


# ---------------------------------------------------------------------------
# Secondary Motion for Waist Pouch + 2-seg/3-seg/4-seg Skirt + Bag (12-Kid Safe!)
# ---------------------------------------------------------------------------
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
            # When a leg kicks forward while torso pitches back (e.g. marble slip!), do not drop front hem into kicking thigh!
            grav_follow = 0.85 if max_fwd_thigh < 18.0 else lerp(0.85, 0.25, clamp((max_fwd_thigh - 18.0) / 28.0, 0.0, 1.0))
            root_pitch_x = clamp(pelvis_pitch * grav_follow - root_lift_deg, -34.0, 16.0)
        root_roll_y  = clamp(-pelvis_roll * (0.45 if has_03 else 0.68) + root_roll_help, -13.0, 13.0)
        q_grav = Quaternion(Vector((1.0, 0.0, 0.0)), deg(root_pitch_x)) @ \
                 Quaternion(Vector((0.0, 1.0, 0.0)), deg(root_roll_y))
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
                # Forward-kick clearance on 3-seg / 4-seg tiered skirts (Oriang/Narda) during high marble-slip kick!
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

    # 2. Canonical waist ammo pouch (`pouch_swing`)
    pb_pouch = arm.pose.bones.get("pouch_swing")
    if pb_pouch is not None:
        skirt_pouch_clear = max(0.0, (fr_flare_deg - 10.0) * 0.55)
        grav_x = clamp(pelvis_pitch * 0.55 + pouch_back_deg - skirt_pouch_clear * 0.35, -55.0, 22.0)
        out_y  = clamp(-pelvis_roll * 0.40 + pouch_out_deg + skirt_pouch_clear * 0.65, -10.0, 38.0)
        q_pouch = Quaternion(Vector((0.0, 1.0, 0.0)), deg(out_y)) @ Quaternion(Vector((1.0, 0.0, 0.0)), deg(grav_x))
        apply_bone_world_delta_rot(arm, pb_pouch, q_pouch)

    # 3. Optional hip bag (C05_Oriang portability)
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
    foot_l_xy=( 0.114, -0.052), foot_r_xy=(-0.114,  0.048),
    foot_l_z=0.0, foot_r_z=0.0,
    foot_l_pitch=0.0, foot_r_pitch=0.0,
    foot_l_yaw=0.0, foot_r_yaw=0.0,
    ball_l_flat=False, ball_r_flat=False,
    knee_l_bias=Vector(( 0.15, -0.38, -0.08)),
    knee_r_bias=Vector((-0.15, -0.38, -0.08)),
    hand_l_tgt=Vector(( 0.18, -0.11, 0.54)),
    hand_r_tgt=Vector((-0.18, -0.11, 0.54)),
    hand_l_head_off=None,
    hand_r_head_off=None,
    elbow_l_off=Vector(( 0.22,  0.18, -0.12)),
    elbow_r_off=Vector((-0.22,  0.18, -0.12)),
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
    pigtail_sway_x=0.0, pigtail_bounce=0.0, pigtail_sway_y=0.0,
    pigtail_wave_phase=0.0, pigtail_wave_amp=0.0,
    hair_sway_x=0.0, hair_sway_y=0.0,
    hair_wave_phase=0.0, hair_wave_amp=0.0,
    proportional=False,
):
    """
    Rest-origin-normalized, rest-roll-agnostic pose applier for ALL 12 KALYEAH Youngstars!
    Automatically drives `pose_pamela_pigtails` on C11_Pamela, `pose_tere_hair` on C10_Tere,
    and `pose_pouch_and_skirt` on all canonical pouches, skirts, and hip bags!
    """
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
        head_pitch=head_pitch,
        head_yaw=head_yaw,
        sway_x=pigtail_sway_x if (pigtail_sway_x != 0.0 or hair_sway_x == 0.0) else hair_sway_x,
        bounce=pigtail_bounce,
        head_roll=head_roll,
        spine_pitch=spine_pitch,
        pelvis_pitch=pelvis_pitch,
        sway_y=pigtail_sway_y if (pigtail_sway_y != 0.0 or hair_sway_y == 0.0) else hair_sway_y,
        wave_phase=pigtail_wave_phase if pigtail_wave_phase != 0.0 else hair_wave_phase,
        wave_amp=pigtail_wave_amp if pigtail_wave_amp != 0.0 else hair_wave_amp,
    )
    pose_tere_hair(
        arm,
        head_pitch=head_pitch,
        head_yaw=head_yaw,
        sway_x=hair_sway_x if hair_sway_x != 0.0 else pigtail_sway_x,
        sway_y=hair_sway_y if hair_sway_y != 0.0 else pigtail_sway_y,
        head_roll=head_roll,
        spine_pitch=spine_pitch,
        pelvis_pitch=pelvis_pitch,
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
# C11_Pamela measured proportions: pelZ=0.4350, footZ=0.0680, shZ=0.6880, armL=0.2369, legL=0.3499
# ---------------------------------------------------------------------------
def eval_pamela_ready(u=0.0):
    """Poised, clever, graceful young strategist ready stance w/ lively twin pigtails."""
    w = u * 2.0 * math.pi
    b = math.sin(w)
    return dict(
        pelvis_dx=0.004, pelvis_dy=0.0, pelvis_dz=-0.026 + 0.006 * b,
        pelvis_pitch=-3.0, pelvis_roll=2.0, pelvis_yaw=-8.0,
        spine_pitch=-3.0, spine_roll=-2.0, spine_yaw=8.0,
        head_pitch=4.0, head_roll=-5.0, head_yaw=2.0,
        clav_lift_l=4.0, clav_lift_r=4.0,
        clav_fwd_l=4.0, clav_fwd_r=4.0,
        foot_l_xy=( 0.114, -0.052), foot_r_xy=(-0.114,  0.048),
        foot_l_z=0.0, foot_r_z=0.0,
        foot_l_pitch=0.0, foot_r_pitch=0.0,
        foot_l_yaw=11.0, foot_r_yaw=-13.0,
        ball_l_flat=False, ball_r_flat=False,
        knee_l_bias=Vector(( 0.16, -0.36, -0.08)),
        knee_r_bias=Vector((-0.16, -0.36, -0.08)),
        hand_l_tgt=Vector(( 0.188, -0.100, 0.525 + 0.006 * b)),
        hand_r_tgt=Vector((-0.188, -0.105, 0.525 + 0.006 * b)),
        elbow_l_off=Vector(( 0.22,  0.18, -0.12)),
        elbow_r_off=Vector((-0.22,  0.18, -0.12)),
        hand_aim_l=Vector(( 0.16, -0.68, -0.72)),
        hand_aim_r=Vector((-0.16, -0.68, -0.72)),
        palm_l=Vector((-0.88, -0.22, -0.22)),
        palm_r=Vector(( 0.88, -0.22, -0.22)),
        hand_curl_l=0.28, hand_curl_r=0.28,
        hand_spread_l=0.38, hand_spread_r=0.38,
        grip_l='grace', grip_r='grace',
        pouch_out_deg=5.0, pouch_back_deg=1.0,
        pigtail_sway_x=0.06 * math.cos(w), pigtail_bounce=0.12 * b, pigtail_sway_y=0.06,
        pigtail_wave_phase=w, pigtail_wave_amp=0.10,
    )


# ===========================================================================
# SKILL 1 — HOLENS MARBLE SPILL (Equip 22f, HoldLoop 48f, SpillCast 28f)
# Glistening cat's-eye holens scoop, poised juggling hold & wide underhand scatter!
# ===========================================================================
def eval_holens_hold_loop(u):
    """
    2. AN_C11_Pamela_Holens_HoldLoop (1..48, SEAMLESS LOOP f1 == f48!):
    Poised tactical scatter stance:
      - Cupped right palm proudly rattling/juggling glistening holens marbles at chest height (palm UP!)
      - Left hand balanced gracefully out-left (keeping her swan shirt & bead necklace 100% unobstructed!)
      - Clever poised head tilt & lively bouncing twin pigtails!
    (QA PANEL 1 at f12 -> u = 11/47 ~ 0.2340!)
    """
    w  = u * 2.0 * math.pi
    s1 = math.sin(w)
    c1 = math.cos(w)
    s2 = math.sin(2.0 * w)
    c2 = math.cos(2.0 * w)
    juggle = 0.5 - 0.5 * c2          # double-time rhythmic marble rattle bounce!

    return dict(
        pelvis_dx=-0.012 + 0.016 * s1,
        pelvis_dy=-0.004 + 0.005 * c1,
        pelvis_dz=-0.036 + 0.012 * c2,
        pelvis_pitch=-4.5 - 1.5 * juggle,
        pelvis_roll=3.5 * s1 + 1.5,
        pelvis_yaw=-14.0 + 5.0 * s1,
        spine_pitch=-3.5 + 2.0 * juggle,
        spine_roll=-4.5 * s1 - 2.0,
        spine_yaw=11.0 - 4.5 * s1,
        head_pitch=5.0 + 2.5 * c2,
        head_roll=-9.5 - 3.5 * s1,     # clever confident young strategist head tilt!
        head_yaw=6.0 + 3.5 * c1,
        clav_lift_l=7.0 + 2.5 * juggle,
        clav_lift_r=11.0 + 3.5 * juggle,
        clav_fwd_l=10.0 + 2.0 * c1,
        clav_fwd_r=12.0 - 2.5 * s1,
        foot_l_xy=( 0.118, -0.066),
        foot_r_xy=(-0.120,  0.058),
        foot_l_z=0.0, foot_r_z=0.0,
        foot_l_pitch=0.0, foot_r_pitch=0.0,
        foot_l_yaw=14.0, foot_r_yaw=-16.0,
        ball_l_flat=False, ball_r_flat=False,
        knee_l_bias=Vector(( 0.16, -0.37, -0.06)),
        knee_r_bias=Vector((-0.16, -0.37, -0.06)),
        # Cupped right palm proudly cradling & playfully rattling glistening cat's-eye holens (thumb pitik-ready!)
        hand_r_tgt=Vector((-0.174 + 0.012 * s1, -0.214 - 0.014 * c1, 0.580 + 0.025 * c2)),
        elbow_r_off=Vector((-0.22,  0.16, -0.24)),
        hand_aim_r=Vector((-0.24, -0.94,  0.24 + 0.08 * c2)),
        palm_r=Vector(( 0.24, -0.18,  0.95)),         # crisp upturned open palm facing 3/4-up showcasing marbles!
        hand_curl_r=0.20, hand_spread_r=0.28, grip_r='holens_cup',
        # Left hand balanced gracefully out-down-left (clean open diagonal silhouette showcasing swan shirt & necklace!)
        hand_l_tgt=Vector(( 0.236 + 0.014 * c1, -0.108 - 0.010 * s1, 0.506 + 0.014 * s1)),
        elbow_l_off=Vector(( 0.24,  0.16, -0.14)),
        hand_aim_l=Vector(( 0.68, -0.52, -0.52 + 0.08 * s1)),
        palm_l=Vector((-0.34, -0.34, -0.88)),
        hand_curl_l=0.14, hand_spread_l=0.64, grip_l='grace',
        blink_l=0.0, blink_r=0.0,
        pouch_out_deg=7.5 + 2.5 * juggle, pouch_back_deg=2.0 * c2,
        # Lively bouncing & swinging twin pigtails!
        pigtail_sway_x=-0.30 * c1,
        pigtail_bounce=0.45 * c2 + 0.12,
        pigtail_sway_y=0.14 + 0.08 * juggle,
        pigtail_wave_phase=w,
        pigtail_wave_amp=0.22,
    )


def eval_holens_equip(u):
    """
    1. AN_C11_Pamela_Holens_Equip (1..22, non-loop):
      f1..f12  : Scoops a glistening handful of cat's-eye holens marbles from her front-right waist pouch!
      f13..f22 : Lifts marbles smoothly up to chest height, cradling them proudly in cupped right palm w/ clever tilt!
    """
    ready = eval_pamela_ready(0.0)
    hold0 = eval_holens_hold_loop(0.0)

    # f8..f11 (u~0.42): Nimble scoop right at her front-right waist pouch (-0.069, -0.092, 0.471)!
    scoop_pouch = dict(
        pelvis_dx=0.008, pelvis_dy=-0.004, pelvis_dz=-0.044,
        pelvis_pitch=-6.0, pelvis_roll=4.0, pelvis_yaw=-6.0,
        spine_pitch=-7.0, spine_roll=-4.0, spine_yaw=-4.0,
        head_pitch=-16.0, head_roll=7.0, head_yaw=-14.0,    # glancing down cleverly at her waist pouch!
        clav_lift_l=5.0, clav_lift_r=2.0, clav_fwd_l=8.0, clav_fwd_r=14.0,
        foot_l_xy=( 0.116, -0.058), foot_r_xy=(-0.116,  0.052),
        foot_l_z=0.0, foot_r_z=0.0,
        foot_l_pitch=0.0, foot_r_pitch=0.0,
        foot_l_yaw=12.0, foot_r_yaw=-14.0,
        ball_l_flat=False, ball_r_flat=False,
        knee_l_bias=Vector(( 0.16, -0.37, -0.06)),
        knee_r_bias=Vector((-0.16, -0.37, -0.06)),
        hand_l_tgt=Vector(( 0.195, -0.115, 0.535)),
        elbow_l_off=Vector(( 0.24,  0.14, -0.14)),
        hand_aim_l=Vector(( 0.34, -0.82, -0.46)),
        palm_l=Vector((-0.78, -0.26, -0.56)),
        hand_curl_l=0.18, hand_spread_l=0.58, grip_l='grace',
        # Right hand cleanly scooping beside front-right waist pouch (no hip clip!)
        hand_r_tgt=Vector((-0.128, -0.155, 0.448)),
        elbow_r_off=Vector((-0.24,  0.18, -0.08)),
        hand_aim_r=Vector(( 0.36, -0.62, -0.70)),
        palm_r=Vector(( 0.86,  0.34,  0.38)),
        hand_curl_r=0.60, hand_spread_r=0.16, grip_r='holens_scoop',
        pouch_out_deg=11.0, pouch_back_deg=-4.0,
        pigtail_sway_x=0.18, pigtail_bounce=-0.18, pigtail_sway_y=0.14,
        pigtail_wave_phase=1.1, pigtail_wave_amp=0.16,
    )

    # f16 (u~0.72): Proud slight bounce lifting cupped palm into view!
    proud_lift = dict(hold0)
    proud_lift["pelvis_dz"] = -0.022
    proud_lift["head_roll"] = -12.0
    proud_lift["hand_r_tgt"] = Vector((-0.188, -0.196, 0.630))
    proud_lift["pigtail_bounce"] = 0.65
    proud_lift["pigtail_sway_x"] = -0.24

    if u < 0.38:
        return blend_pose_dicts(ready, scoop_pouch, smoothstep(u / 0.38))
    elif u < 0.54:
        # Subtle scoop-grab jiggle inside pouch!
        s = (u - 0.38) / 0.16
        res = dict(scoop_pouch)
        res["hand_r_tgt"] = scoop_pouch["hand_r_tgt"] + Vector((0.008 * math.sin(s * math.pi), -0.012 * math.sin(s * math.pi), -0.010 * math.sin(s * math.pi)))
        res["pouch_out_deg"] = 11.0 + 4.0 * math.sin(s * math.pi)
        return res
    elif u < 0.78:
        s = ease_out_cubic((u - 0.54) / 0.24)
        res = blend_pose_dicts(scoop_pouch, proud_lift, s)
        res["grip_r"] = 'holens_cup' if s > 0.35 else 'holens_scoop'
        return res
    else:
        return blend_pose_dicts(proud_lift, hold0, smoothstep((u - 0.78) / 0.22))


def eval_holens_spill_cast(u):
    """
    3. AN_C11_Pamela_Holens_SpillCast (1..28, non-loop):
      f1..f8   : Drops knees slightly & coils back-right loading wide underhand marble scatter!
      f9..f15  : Sweeps right hand briskly forward & wide-open fanning marbles across the street!
                 (QA PANEL 2 at f13 -> u = 12/27 = 0.4444 -> peak crisp open-palm marble-fanning scatter!)
      f16..f22 : Graceful wrist follow-through watching marbles scatter across the concrete!
      f23..f28 : Smooth poised recovery back to grounded ready stance!
    """
    hold0 = eval_holens_hold_loop(0.0)
    ready = eval_pamela_ready(0.0)

    # f7..f8 (u~0.25): Punchy 3-beat low-knee anticipation coiling back-right for authentic Holens pitik/scatter toss!
    wind_up = dict(
        pelvis_dx=-0.024, pelvis_dy=0.016, pelvis_dz=-0.104,
        pelvis_pitch=-13.0, pelvis_roll=6.0, pelvis_yaw=-30.0,
        spine_pitch=-11.5, spine_roll=-5.0, spine_yaw=-20.0,
        head_pitch=15.0, head_roll=-7.0, head_yaw=42.0,
        clav_lift_l=11.0, clav_lift_r=2.0, clav_fwd_l=18.0, clav_fwd_r=-16.0,
        foot_l_xy=( 0.126, -0.090), foot_r_xy=(-0.130,  0.090),
        foot_l_z=0.0, foot_r_z=0.0,
        foot_l_pitch=0.0, foot_r_pitch=0.0,
        foot_l_yaw=13.0, foot_r_yaw=-24.0,
        ball_l_flat=False, ball_r_flat=False,
        knee_l_bias=Vector(( 0.17, -0.39, -0.05)),
        knee_r_bias=Vector((-0.18, -0.35, -0.06)),
        hand_l_tgt=Vector(( 0.172, -0.220, 0.558)),
        elbow_l_off=Vector(( 0.25,  0.08, -0.14)),
        hand_aim_l=Vector((-0.08, -0.96,  0.26)),
        palm_l=Vector((-0.78, -0.22, -0.58)),
        hand_curl_l=0.14, hand_spread_l=0.62, grip_l='grace',
        # Cupped right hand coiled low & wide-right ready to snap-fan marbles across the concrete!
        hand_r_tgt=Vector((-0.242,  0.026, 0.446)),
        elbow_r_off=Vector((-0.27,  0.23, -0.06)),
        hand_aim_r=Vector((-0.46, -0.80, -0.38)),
        palm_r=Vector(( 0.28, -0.44,  0.85)),
        hand_curl_r=0.36, hand_spread_r=0.22, grip_r='holens_cup',
        pouch_out_deg=12.0, pouch_back_deg=-6.0,
        pigtail_sway_x=0.52, pigtail_bounce=-0.24, pigtail_sway_y=0.26,
        pigtail_wave_phase=0.9, pigtail_wave_amp=0.24,
    )

    # f13 (u=12/27=0.4444, QA PANEL 2!): CRISP WIDE UNDERHAND HOLENS PITIK-FANNING SCATTER RELEASE!
    fan_release = dict(
        pelvis_dx=0.020, pelvis_dy=-0.048, pelvis_dz=-0.068,
        pelvis_pitch=-11.5, pelvis_roll=-6.0, pelvis_yaw=26.0,
        spine_pitch=-6.5, spine_roll=6.0, spine_yaw=24.0,
        head_pitch=10.5, head_roll=-11.0, head_yaw=-36.0,    # keen eyes tracking her fanning marble arc!
        clav_lift_l=15.0, clav_lift_r=15.0, clav_fwd_l=-14.0, clav_fwd_r=30.0,
        foot_l_xy=( 0.130, -0.112), foot_r_xy=(-0.130,  0.102),
        foot_l_z=0.0, foot_r_z=0.022,
        foot_l_pitch=0.0, foot_r_pitch=-15.0,
        foot_l_yaw=10.0, foot_r_yaw=-14.0,
        ball_l_flat=False, ball_r_flat=True,
        knee_l_bias=Vector(( 0.16, -0.40, -0.05)),
        knee_r_bias=Vector((-0.17, -0.35, -0.08)),
        # Left arm flung gracefully back-left for crisp open athletic counter-balance!
        hand_l_tgt=Vector(( 0.268,  0.024, 0.592)),
        elbow_l_off=Vector(( 0.26,  0.18, -0.08)),
        hand_aim_l=Vector(( 0.82,  0.34, -0.46)),
        palm_l=Vector((-0.34, -0.68, -0.64)),
        hand_curl_l=0.10, hand_spread_l=0.72, grip_l='grace',
        # Right hand swept briskly FORWARD & WIDE-OPEN releasing the glistening marble fan!
        hand_r_tgt=Vector((-0.010, -0.314, 0.568)),
        elbow_r_off=Vector((-0.24,  0.02, -0.18)),
        hand_aim_r=Vector(( 0.34, -0.89,  0.30)),
        palm_r=Vector(( 0.06, -0.26,  0.96)),                # wide-open upturned scattering palm!
        hand_curl_r=0.02, hand_spread_r=0.98, grip_r='holens_fan',
        pouch_out_deg=12.0, pouch_back_deg=-7.5,
        pigtail_sway_x=-0.64, pigtail_bounce=0.68, pigtail_sway_y=0.48,
        pigtail_wave_phase=2.4, pigtail_wave_amp=0.32,
    )

    # f17..f21: Graceful dancer-like wrist follow-through sweeping slightly up-across-left!
    follow_through = dict(fan_release)
    follow_through["pelvis_dz"] = -0.036
    follow_through["pelvis_pitch"] = -5.0
    follow_through["spine_pitch"] = 3.0
    follow_through["head_pitch"] = 6.0
    follow_through["head_roll"] = -12.0
    follow_through["hand_r_tgt"] = Vector(( 0.038, -0.245, 0.618))
    follow_through["elbow_r_off"] = Vector((-0.22, -0.02, -0.10))
    follow_through["hand_aim_r"] = Vector(( 0.48, -0.78,  0.40))
    follow_through["palm_r"]     = Vector(( 0.36, -0.40,  0.84))
    follow_through["grip_r"]     = 'grace'
    follow_through["pigtail_sway_x"] = -0.32
    follow_through["pigtail_bounce"] = 0.36
    follow_through["pigtail_sway_y"] = 0.26

    if u < 0.26:
        return blend_pose_dicts(hold0, wind_up, smoothstep(u / 0.26))
    elif u < 0.48:
        # f8..f14: Brisk wide underhand marble-fanning scatter sweep! (QA Panel 2 at f13 -> u=0.4444!)
        s = (u - 0.26) / 0.22
        se = ease_out_cubic(s)
        res = blend_pose_dicts(wind_up, fan_release, se)
        # Smooth underhand arc dipping gracefully mid-swing!
        res["hand_r_tgt"].z -= 0.048 * math.sin(s * math.pi)
        res["grip_r"] = 'holens_fan' if s > 0.42 else 'holens_cup'
        res["foot_r_z"] = max(res["foot_r_z"], 0.088 * math.sin(deg(max(0.0, -res["foot_r_pitch"]))))
        res["ball_r_flat"] = res["foot_r_pitch"] < -2.0
        return res
    elif u < 0.74:
        # f15..f21: Graceful wrist follow-through!
        s = smoothstep((u - 0.48) / 0.26)
        res = blend_pose_dicts(fan_release, follow_through, s)
        res["foot_r_pitch"] = lerp(-15.0, -6.0, s)
        res["foot_r_z"] = max(0.0, 0.088 * math.sin(deg(max(0.0, -res["foot_r_pitch"]))))
        res["ball_r_flat"] = res["foot_r_pitch"] < -2.0
        return res
    else:
        # f22..f28: Smooth poised recovery to grounded ready stance!
        s = smoothstep((u - 0.74) / 0.26)
        res = blend_pose_dicts(follow_through, ready, s)
        res["foot_r_pitch"] = lerp(-6.0, 0.0, smoothstep(min(1.0, s * 1.8)))
        res["foot_r_z"] = max(0.0, 0.088 * math.sin(deg(max(0.0, -res["foot_r_pitch"]))))
        res["ball_r_flat"] = res["foot_r_pitch"] < -2.0
        return res


# ===========================================================================
# SKILL 2 — PATINTERO LINE GUARD (Equip 22f, HoldLoop 48f, DrawCast 32f)
# Street-chalk measure, tactical corridor stance & nimble low gymnast chalk sweep!
# ===========================================================================
def eval_patintero_hold_loop(u):
    """
    5. AN_C11_Pamela_Patintero_HoldLoop (1..48, SEAMLESS LOOP f1 == f48!):
    Focused street-strategist stance leaning slightly forward:
      - Right hand holding street chalk poised ready to drop & trace
      - Left hand sighting horizontally along the corridor edge
      - Gentle focused breathing bob & playful twin pigtail sway!
    """
    w  = u * 2.0 * math.pi
    s1 = math.sin(w)
    c1 = math.cos(w)
    c2 = math.cos(2.0 * w)
    breathe = 0.5 - 0.5 * c2

    return dict(
        pelvis_dx=-0.012 + 0.018 * s1,
        pelvis_dy=-0.016,
        pelvis_dz=-0.068 + 0.011 * c2,
        pelvis_pitch=-11.5 - 1.5 * breathe,
        pelvis_roll=3.2 * s1,
        pelvis_yaw=-14.0 + 4.5 * s1,
        spine_pitch=-9.0 - 1.5 * breathe,
        spine_roll=-3.6 * s1,
        spine_yaw=8.5 - 3.5 * s1,
        head_pitch=15.0 + 2.0 * breathe,
        head_roll=-5.5 - 2.5 * s1,
        head_yaw=10.0 - 4.0 * s1,
        clav_lift_l=11.0 + 2.0 * breathe,
        clav_lift_r=9.0 + 2.0 * breathe,
        clav_fwd_l=10.0,
        clav_fwd_r=12.0 - 2.5 * s1,
        # Authentic wide agile Filipino Patintero / Tubigan line-guard stance!
        foot_l_xy=( 0.136, -0.094),
        foot_r_xy=(-0.136,  0.090),
        foot_l_z=0.0, foot_r_z=0.0,
        foot_l_pitch=0.0, foot_r_pitch=0.0,
        foot_l_yaw=15.0, foot_r_yaw=-22.0,
        ball_l_flat=False, ball_r_flat=False,
        knee_l_bias=Vector(( 0.18, -0.39, -0.05)),
        knee_r_bias=Vector((-0.19, -0.36, -0.06)),
        # Outstretched left Patintero line-guard arm sighting & blocking horizontally across the street!
        hand_l_tgt=Vector(( 0.242 + 0.016 * s1, -0.205 - 0.010 * c1, 0.562 + 0.010 * c2)),
        elbow_l_off=Vector(( 0.26,  0.06, -0.14)),
        hand_aim_l=Vector(( 0.58, -0.81, -0.06)),
        palm_l=Vector((-0.12, -0.10, -0.98)),
        hand_curl_l=0.06, hand_spread_l=0.14, grip_l='patintero_measure',
        # Right hand holding Manila sidewalk chalk poised wide-low ready to drop & trace!
        hand_r_tgt=Vector((-0.206 - 0.010 * s1, -0.182 - 0.010 * c1, 0.504 + 0.014 * c2)),
        elbow_r_off=Vector((-0.25,  0.14, -0.12)),
        hand_aim_r=Vector((-0.22, -0.80, -0.56)),
        palm_r=Vector(( 0.88, -0.26, -0.38)),
        hand_curl_r=0.58, hand_spread_r=0.18, grip_r='chalk_pinch',
        blink_l=0.0, blink_r=0.0,
        pouch_out_deg=8.5 + 2.0 * breathe, pouch_back_deg=-2.5,
        pigtail_sway_x=-0.22 * c1,
        pigtail_bounce=0.25 * c2,
        pigtail_sway_y=0.16 + 0.06 * breathe,
        pigtail_wave_phase=w,
        pigtail_wave_amp=0.16,
    )


def eval_patintero_equip(u):
    """
    4. AN_C11_Pamela_Patintero_Equip (1..22, non-loop):
      f1..f11  : Draws her street-chalk stick gracefully up w/ right fingers from waist pouch!
      f12..f22 : Left arm gestures horizontally measuring out the Patintero guard line into HoldLoop!
    """
    ready = eval_pamela_ready(0.0)
    hold0 = eval_patintero_hold_loop(0.0)

    # f8: Drawing chalk stick gracefully up from pouch while left hand prepares horizontal measure!
    draw_chalk = dict(
        pelvis_dx=0.004, pelvis_dy=-0.006, pelvis_dz=-0.044,
        pelvis_pitch=-7.0, pelvis_roll=2.0, pelvis_yaw=-10.0,
        spine_pitch=-6.0, spine_roll=-2.0, spine_yaw=4.0,
        head_pitch=-4.0, head_roll=-6.0, head_yaw=-6.0,
        clav_lift_l=8.0, clav_lift_r=10.0, clav_fwd_l=16.0, clav_fwd_r=12.0,
        foot_l_xy=( 0.120, -0.072), foot_r_xy=(-0.122,  0.068),
        foot_l_z=0.0, foot_r_z=0.0,
        foot_l_pitch=0.0, foot_r_pitch=0.0,
        foot_l_yaw=12.0, foot_r_yaw=-16.0,
        ball_l_flat=False, ball_r_flat=False,
        knee_l_bias=Vector(( 0.16, -0.38, -0.06)),
        knee_r_bias=Vector((-0.17, -0.36, -0.06)),
        # Left hand starting right-of-center ready to glide horizontally outward measuring the line!
        hand_l_tgt=Vector(( 0.042, -0.225, 0.562)),
        elbow_l_off=Vector(( 0.24,  0.08, -0.14)),
        hand_aim_l=Vector((-0.34, -0.92, -0.14)),
        palm_l=Vector((-0.12, -0.16, -0.98)),
        hand_curl_l=0.06, hand_spread_l=0.14, grip_l='patintero_measure',
        # Right hand lifting crisp chalk stick up gracefully!
        hand_r_tgt=Vector((-0.168, -0.165, 0.575)),
        elbow_r_off=Vector((-0.24,  0.14, -0.14)),
        hand_aim_r=Vector((-0.12, -0.86,  0.50)),
        palm_r=Vector(( 0.86, -0.26,  0.44)),
        hand_curl_r=0.58, hand_spread_r=0.18, grip_r='chalk_pinch',
        pouch_out_deg=8.0, pouch_back_deg=-2.0,
        pigtail_sway_x=0.14, pigtail_bounce=0.30, pigtail_sway_y=0.14,
        pigtail_wave_phase=1.0, pigtail_wave_amp=0.16,
    )

    # f16: Sweeping horizontal measure across left corridor!
    measure_wide = dict(hold0)
    measure_wide["hand_l_tgt"] = Vector(( 0.232, -0.182, 0.575))
    measure_wide["hand_aim_l"] = Vector(( 0.62, -0.78, -0.08))
    measure_wide["head_yaw"] = 18.0
    measure_wide["pigtail_sway_x"] = -0.28
    measure_wide["pigtail_bounce"] = 0.24

    if u < 0.36:
        s = smoothstep(u / 0.36)
        res = blend_pose_dicts(ready, draw_chalk, s)
        res["grip_r"] = 'chalk_pinch' if s > 0.35 else 'grace'
        res["grip_l"] = 'patintero_measure' if s > 0.45 else 'grace'
        return res
    elif u < 0.72:
        # Left arm glides cleanly left-to-right-to-left measuring out the Patintero corridor!
        return blend_pose_dicts(draw_chalk, measure_wide, ease_in_out_cubic((u - 0.36) / 0.36))
    else:
        return blend_pose_dicts(measure_wide, hold0, smoothstep((u - 0.72) / 0.28))


def eval_patintero_draw_cast(u):
    """
    6. AN_C11_Pamela_Patintero_DrawCast (1..32, non-loop):
      f1..f10  : Nimble gymnast-like sweeping low lunge! Drops low w/ knees asymmetrically split (ZERO knee/thigh clip!)
      f11..f21 : SWEEPS right chalk hand swiftly LEFT-TO-RIGHT across the asphalt tracing the Patintero ambush line!
                 (QA PANEL 3 at f16 -> u = 15/31 = 0.4839 -> right mid-sweep across the concrete!)
      f22..f32 : Rises crisply & gracefully upright back to grounded ready stance!
    """
    hold0 = eval_patintero_hold_loop(0.0)
    ready = eval_pamela_ready(0.0)

    # f10..f11 (u~0.31): Low gymnast lunge start — right chalk hand set low on LEFT side of corridor clear of knees!
    sweep_start = dict(
        pelvis_dx=0.022, pelvis_dy=-0.056, pelvis_dz=-0.206,
        pelvis_pitch=-32.0, pelvis_roll=-4.0, pelvis_yaw=20.0,
        spine_pitch=-36.0, spine_roll=5.0, spine_yaw=16.0,
        head_pitch=32.0, head_roll=-6.0, head_yaw=-18.0,     # keen eyes locked onto chalk line on asphalt!
        clav_lift_l=20.0, clav_lift_r=-14.0, clav_fwd_l=-10.0, clav_fwd_r=26.0,
        foot_l_xy=( 0.158, -0.132), foot_r_xy=(-0.158,  0.132),
        foot_l_z=0.0, foot_r_z=0.0,
        foot_l_pitch=0.0, foot_r_pitch=0.0,
        foot_l_yaw=18.0, foot_r_yaw=-24.0,
        ball_l_flat=False, ball_r_flat=False,
        # Knees split wide & cleanly clear while chalk sweeps low along Y=-0.28 (ZERO knee/thigh clip!)
        knee_l_bias=Vector(( 0.25, -0.34,  0.00)),
        knee_r_bias=Vector((-0.26, -0.28, -0.04)),
        # Left arm gracefully extended out-left below shoulder line like a rhythmic gymnast counter-balance!
        hand_l_tgt=Vector(( 0.315, -0.110, 0.375)),
        elbow_l_off=Vector(( 0.28,  0.14, -0.06)),
        hand_aim_l=Vector(( 0.86, -0.18, -0.48)),
        palm_l=Vector((-0.24, -0.54, -0.80)),
        hand_curl_l=0.10, hand_spread_l=0.68, grip_l='grace',
        # Right chalk hand poised genuinely LOW right over the asphalt on LEFT edge of the line!
        hand_r_tgt=Vector(( 0.042, -0.278, 0.118)),
        elbow_r_off=Vector((-0.22,  0.04,  0.08)),
        hand_aim_r=Vector(( 0.06, -0.28, -0.96)),
        palm_r=Vector(( 0.90, -0.36,  0.22)),
        hand_curl_r=0.56, hand_spread_r=0.18, grip_r='chalk_pinch',
        pouch_out_deg=13.0, pouch_back_deg=-10.0,
        pigtail_sway_x=-0.36, pigtail_bounce=-0.10, pigtail_sway_y=0.46,
        pigtail_wave_phase=1.2, pigtail_wave_amp=0.22,
    )

    # f16 (u=15/31=0.4839, QA PANEL 3!): SWIFT LOW GYMNAST MID-SWEEP ACROSS THE ASPHALT TRACING PATINTERO LINE!
    sweep_mid = dict(
        pelvis_dx=0.004, pelvis_dy=-0.060, pelvis_dz=-0.210,
        pelvis_pitch=-33.0, pelvis_roll=2.0, pelvis_yaw=6.0,
        spine_pitch=-38.0, spine_roll=-4.0, spine_yaw=-2.0,
        head_pitch=34.0, head_roll=-10.0, head_yaw=-6.0,     # intense strategist focus tracking her chalk tip!
        # Left arm sweeping clearly OUT-LEFT below head/pigtails into unmistakable rhythmic gymnast silhouette!
        clav_lift_l=12.0, clav_lift_r=-15.0, clav_fwd_l=-12.0, clav_fwd_r=22.0,
        foot_l_xy=( 0.158, -0.132), foot_r_xy=(-0.158,  0.132),
        foot_l_z=0.0, foot_r_z=0.0,
        foot_l_pitch=0.0, foot_r_pitch=0.0,
        foot_l_yaw=18.0, foot_r_yaw=-24.0,
        ball_l_flat=False, ball_r_flat=False,
        knee_l_bias=Vector(( 0.25, -0.34,  0.00)),
        knee_r_bias=Vector((-0.26, -0.28, -0.04)),
        hand_l_tgt=Vector(( 0.328, -0.118, 0.382)),
        elbow_l_off=Vector(( 0.28,  0.14, -0.06)),
        hand_aim_l=Vector(( 0.90, -0.16, -0.40)),
        palm_l=Vector((-0.22, -0.46, -0.86)),
        hand_curl_l=0.08, hand_spread_l=0.72, grip_l='grace',
        # Right chalk hand sweeping GENUINELY LOW across asphalt (fingertips ~6cm off ground gripping chalk snugly!)
        hand_r_tgt=Vector((-0.095, -0.276, 0.112)),
        elbow_r_off=Vector((-0.24,  0.08,  0.10)),
        hand_aim_r=Vector((-0.14, -0.24, -0.96)),
        palm_r=Vector(( 0.88, -0.40,  0.24)),
        hand_curl_r=0.56, hand_spread_r=0.18, grip_r='chalk_pinch',
        pouch_out_deg=14.0, pouch_back_deg=-11.0,
        # Twin pigtails streaming dynamically behind shoulders during fast left-to-right chalk sweep!
        pigtail_sway_x=0.54, pigtail_bounce=0.45, pigtail_sway_y=0.56,
        pigtail_wave_phase=2.6, pigtail_wave_amp=0.30,
    )

    # f21 (u~0.66): Crisp finish of chalk line out on the RIGHT edge, flaring chalk slightly off the ground!
    sweep_end = dict(
        pelvis_dx=-0.020, pelvis_dy=-0.050, pelvis_dz=-0.162,
        pelvis_pitch=-20.0, pelvis_roll=6.0, pelvis_yaw=-20.0,
        spine_pitch=-19.0, spine_roll=-6.0, spine_yaw=-16.0,
        head_pitch=22.0, head_roll=-8.0, head_yaw=24.0,
        clav_lift_l=14.0, clav_lift_r=2.0, clav_fwd_l=-8.0, clav_fwd_r=-6.0,
        foot_l_xy=( 0.150, -0.124), foot_r_xy=(-0.150,  0.122),
        foot_l_z=0.0, foot_r_z=0.0,
        foot_l_pitch=0.0, foot_r_pitch=0.0,
        foot_l_yaw=14.0, foot_r_yaw=-22.0,
        ball_l_flat=False, ball_r_flat=False,
        knee_l_bias=Vector(( 0.22, -0.35, -0.02)),
        knee_r_bias=Vector((-0.24, -0.31, -0.04)),
        hand_l_tgt=Vector(( 0.252, -0.088, 0.562)),
        elbow_l_off=Vector(( 0.26,  0.16, -0.08)),
        hand_aim_l=Vector(( 0.72, -0.44,  0.54)),
        palm_l=Vector((-0.34, -0.58, -0.74)),
        hand_curl_l=0.10, hand_spread_l=0.68, grip_l='grace',
        # Right chalk hand finishing the long Patintero sweep cleanly out-right!
        hand_r_tgt=Vector((-0.242, -0.255, 0.215)),
        elbow_r_off=Vector((-0.26,  0.16,  0.04)),
        hand_aim_r=Vector((-0.44, -0.56, -0.70)),
        palm_r=Vector(( 0.76, -0.52,  0.38)),
        hand_curl_r=0.56, hand_spread_r=0.18, grip_r='chalk_pinch',
        pouch_out_deg=12.0, pouch_back_deg=-9.0,
        pigtail_sway_x=0.62, pigtail_bounce=0.52, pigtail_sway_y=0.46,
        pigtail_wave_phase=3.8, pigtail_wave_amp=0.32,
    )

    if u < 0.30:
        # f1..f10: Nimble gymnast drop into low lunge!
        s = ease_in_out_cubic(u / 0.30)
        res = blend_pose_dicts(hold0, sweep_start, s)
        res["foot_l_z"] = 0.026 * math.sin(s * math.pi)
        return res
    elif u < 0.49:
        # f11..f16: Swift left-to-center chalk sweep! (QA Panel 3 at f16 -> u=0.4839!)
        s = smoothstep((u - 0.30) / 0.19)
        return blend_pose_dicts(sweep_start, sweep_mid, s)
    elif u < 0.66:
        # f17..f21: Crisp center-to-right chalk sweep finish!
        s = ease_out_cubic((u - 0.49) / 0.17)
        return blend_pose_dicts(sweep_mid, sweep_end, s)
    else:
        # f22..f32: Rises crisply & gracefully upright!
        s = smoothstep((u - 0.66) / 0.34)
        res = blend_pose_dicts(sweep_end, ready, s)
        res["pigtail_bounce"] = lerp(0.52, 0.12, s) + 0.35 * math.sin(s * math.pi)
        return res


# ===========================================================================
# SKILL 3 — BANGKANG PAPEL SWAN BOAT (Equip 22f, Launch 28f, SteerLoop 48f)
# Delicate origami folding touch, graceful crouch set-down & attentive boat steering!
# ===========================================================================
def eval_boat_steer_loop(u):
    """
    9. AN_C11_Pamela_Boat_SteerLoop (1..48, SEAMLESS LOOP f1 == f48!):
    Attentive crouched focus pose while Pamela steers her remote Bangkang Papel swan boat!
      - Poised athletic crouch (flat grounded soles, knees splayed cleanly clear of arms!)
      - Both hands gently cupping/guiding forward like steering a paper boat down a rain gutter
      - Head tilted intently following its course, subtle rhythmic breathing & lively twin pigtail sway!
    (QA PANEL 5 at f12 -> u = 11/47 ~ 0.2340!)
    """
    w  = u * 2.0 * math.pi
    s1 = math.sin(w)
    c1 = math.cos(w)
    s2 = math.sin(2.0 * w)
    c2 = math.cos(2.0 * w)
    breathe = 0.5 - 0.5 * c2

    return dict(
        pelvis_dx=0.022 * s1,
        pelvis_dy=-0.034 + 0.006 * c1,
        pelvis_dz=-0.150 + 0.012 * c2,
        pelvis_pitch=-17.5 - 2.0 * breathe,
        pelvis_roll=-4.5 * s1,
        pelvis_yaw=-6.0 + 9.0 * s1,
        spine_pitch=-16.5 - 1.5 * breathe,
        spine_roll=5.5 * s1,
        spine_yaw=6.0 + 7.5 * s1,
        head_pitch=16.5 + 2.5 * c2,
        head_roll=-9.0 - 6.8 * s1,     # playfully leaning & tilting like racing a bangkang papel down a rain gutter!
        head_yaw=13.5 * s1,
        clav_lift_l=8.0 + 2.5 * breathe,
        clav_lift_r=8.0 + 2.5 * breathe,
        clav_fwd_l=20.0 + 4.0 * s1,
        clav_fwd_r=20.0 - 4.0 * s1,
        foot_l_xy=( 0.138, -0.096),
        foot_r_xy=(-0.138,  0.094),
        foot_l_z=0.0, foot_r_z=0.0,
        foot_l_pitch=0.0, foot_r_pitch=0.0,
        foot_l_yaw=19.0, foot_r_yaw=-21.0,
        ball_l_flat=False, ball_r_flat=False,
        # Knees cleanly opened outside arms -> 100% ZERO thigh/arm clipping!
        knee_l_bias=Vector(( 0.25, -0.34, -0.03)),
        knee_r_bias=Vector((-0.25, -0.34, -0.03)),
        # Both hands gently cupping & banking left/right steering her origami paper swan around Manila puddles!
        hand_l_tgt=Vector(( 0.134 + 0.030 * s1, -0.320 - 0.016 * c1, 0.364 + 0.022 * s2 + 0.014 * s1)),
        elbow_l_off=Vector(( 0.25,  0.06, -0.10)),
        hand_aim_l=Vector((-0.14 + 0.16 * s1, -0.96, -0.18 + 0.12 * s2)),
        palm_l=Vector((-0.78, -0.22,  0.58)),
        hand_curl_l=0.18, hand_spread_l=0.42, grip_l='boat_steer',
        hand_r_tgt=Vector((-0.134 + 0.030 * s1, -0.320 + 0.016 * c1, 0.348 - 0.022 * s2 - 0.014 * s1)),
        elbow_r_off=Vector((-0.25,  0.06, -0.10)),
        hand_aim_r=Vector(( 0.14 + 0.16 * s1, -0.96, -0.18 - 0.12 * s2)),
        palm_r=Vector(( 0.78, -0.22,  0.58)),
        hand_curl_r=0.18, hand_spread_r=0.42, grip_r='boat_steer',
        blink_l=0.0, blink_r=0.0,
        pouch_out_deg=11.0 + 2.0 * breathe, pouch_back_deg=-7.0,
        # Lively playful twin pigtail sway safely behind her shoulders!
        pigtail_sway_x=-0.36 * c1,
        pigtail_bounce=0.32 * c2 + 0.08,
        pigtail_sway_y=0.26 + 0.06 * breathe,
        pigtail_wave_phase=w,
        pigtail_wave_amp=0.20,
    )


def eval_boat_equip(u):
    """
    7. AN_C11_Pamela_Boat_Equip (1..22, non-loop):
      f1..f14  : Holds her freshly folded origami paper swan boat gently w/ both palms at chest height!
      f15..f22 : Delicately smooths its folded swan wing-tips w/ right fingers while cradling hull in left palm!
    """
    ready = eval_pamela_ready(0.0)

    # f11..f14 (u~0.55): Cradling origami paper swan gently w/ both palms!
    cradle = dict(
        pelvis_dx=0.0, pelvis_dy=-0.004, pelvis_dz=-0.034,
        pelvis_pitch=-5.0, pelvis_roll=1.5, pelvis_yaw=-4.0,
        spine_pitch=-6.0, spine_roll=-1.5, spine_yaw=4.0,
        head_pitch=-14.0, head_roll=-7.0, head_yaw=2.0,     # affectionate fond gaze down at her origami swan!
        clav_lift_l=8.0, clav_lift_r=8.0, clav_fwd_l=18.0, clav_fwd_r=18.0,
        foot_l_xy=( 0.114, -0.056), foot_r_xy=(-0.114,  0.052),
        foot_l_z=0.0, foot_r_z=0.0,
        foot_l_pitch=0.0, foot_r_pitch=0.0,
        foot_l_yaw=12.0, foot_r_yaw=-14.0,
        ball_l_flat=False, ball_r_flat=False,
        knee_l_bias=Vector(( 0.16, -0.37, -0.07)),
        knee_r_bias=Vector((-0.16, -0.37, -0.07)),
        # Both cupped palms cradling origami paper swan gently in front of chest!
        hand_l_tgt=Vector(( 0.072, -0.208, 0.562)),
        elbow_l_off=Vector(( 0.24,  0.10, -0.16)),
        hand_aim_l=Vector((-0.24, -0.94,  0.22)),
        palm_l=Vector((-0.52, -0.12,  0.84)),
        hand_curl_l=0.22, hand_spread_l=0.28, grip_l='boat_cradle',
        hand_r_tgt=Vector((-0.072, -0.208, 0.562)),
        elbow_r_off=Vector((-0.24,  0.10, -0.16)),
        hand_aim_r=Vector(( 0.24, -0.94,  0.22)),
        palm_r=Vector(( 0.52, -0.12,  0.84)),
        hand_curl_r=0.22, hand_spread_r=0.28, grip_r='boat_cradle',
        pouch_out_deg=6.0, pouch_back_deg=0.0,
        pigtail_sway_x=0.08, pigtail_bounce=0.14, pigtail_sway_y=0.14,
        pigtail_wave_phase=0.8, pigtail_wave_amp=0.12,
    )

    # f17..f19: Delicate smoothing stroke along the folded origami swan wing-tips!
    smooth_wing = dict(cradle)
    smooth_wing["pelvis_dz"] = -0.028
    smooth_wing["head_roll"] = -11.0
    smooth_wing["hand_l_tgt"] = Vector(( 0.064, -0.214, 0.556))
    smooth_wing["hand_r_tgt"] = Vector((-0.056, -0.226, 0.612))
    smooth_wing["hand_aim_r"] = Vector(( 0.34, -0.90, -0.28))
    smooth_wing["palm_r"]     = Vector(( 0.68, -0.24, -0.68))
    smooth_wing["grip_r"]     = 'boat_smooth'
    smooth_wing["pigtail_sway_x"] = -0.14
    smooth_wing["pigtail_bounce"] = 0.24

    if u < 0.50:
        s = smoothstep(u / 0.50)
        res = blend_pose_dicts(ready, cradle, s)
        res["grip_l"] = 'boat_cradle' if s > 0.35 else 'grace'
        res["grip_r"] = 'boat_cradle' if s > 0.35 else 'grace'
        return res
    elif u < 0.78:
        s = smoothstep((u - 0.50) / 0.28)
        res = blend_pose_dicts(cradle, smooth_wing, s)
        res["grip_r"] = 'boat_smooth' if s > 0.25 else 'boat_cradle'
        return res
    else:
        # Settles gently back into poised 2-hand cradle ready to crouch & launch!
        return blend_pose_dicts(smooth_wing, cradle, smoothstep((u - 0.78) / 0.22))


def eval_boat_launch(u):
    """
    8. AN_C11_Pamela_Boat_Launch (1..28, non-loop):
      f1..f12  : Bends smoothly into an attentive crouch lowering her origami paper swan boat!
      f13..f18 : Sets origami swan boat delicately onto the street (ZERO thigh/arm clip!)
                 (QA PANEL 4 at f15 -> u = 14/27 = 0.5185 -> graceful crouch set-down!)
      f19..f28 : Gives it a gentle guiding push forward flowing cleanly into Boat_SteerLoop(0.0)!
    """
    equip_end = eval_boat_equip(1.0)
    steer0 = eval_boat_steer_loop(0.0)

    # f13..f18 (QA PANEL 4 at f15 -> u=14/27=0.5185!): Graceful deep attentive crouch setting origami swan onto asphalt!
    crouch_set = dict(
        pelvis_dx=0.0, pelvis_dy=-0.054, pelvis_dz=-0.194,
        pelvis_pitch=-26.0, pelvis_roll=0.0, pelvis_yaw=-4.0,
        spine_pitch=-27.0, spine_roll=0.0, spine_yaw=4.0,
        head_pitch=10.0, head_roll=-7.0, head_yaw=2.0,       # tender attentive gaze right onto her origami swan!
        clav_lift_l=-8.0, clav_lift_r=-8.0, clav_fwd_l=26.0, clav_fwd_r=26.0,
        foot_l_xy=( 0.148, -0.104), foot_r_xy=(-0.148,  0.102),
        foot_l_z=0.0, foot_r_z=0.0,
        foot_l_pitch=0.0, foot_r_pitch=0.0,
        foot_l_yaw=22.0, foot_r_yaw=-22.0,
        ball_l_flat=False, ball_r_flat=False,
        # Knees splayed cleanly wide outside both elbows/arms -> ZERO thigh/arm clipping!
        knee_l_bias=Vector(( 0.28, -0.33,  0.00)),
        knee_r_bias=Vector((-0.28, -0.33,  0.00)),
        # Both cupped hands reaching gently right down to frame the origami swan boat resting on Z=0.000m!
        hand_l_tgt=Vector(( 0.080, -0.328, 0.120)),
        elbow_l_off=Vector(( 0.22,  0.04,  0.06)),
        hand_aim_l=Vector((-0.14, -0.76, -0.64)),
        palm_l=Vector((-0.84, -0.18,  0.50)),
        hand_curl_l=0.18, hand_spread_l=0.30, grip_l='boat_cradle',
        hand_r_tgt=Vector((-0.080, -0.328, 0.120)),
        elbow_r_off=Vector((-0.22,  0.04,  0.06)),
        hand_aim_r=Vector(( 0.14, -0.76, -0.64)),
        palm_r=Vector(( 0.84, -0.18,  0.50)),
        hand_curl_r=0.18, hand_spread_r=0.30, grip_r='boat_cradle',
        pouch_out_deg=13.0, pouch_back_deg=-10.0,
        # Twin pigtails drape gracefully behind shoulders with ZERO neck/shoulder clip!
        pigtail_sway_x=0.06, pigtail_bounce=-0.06, pigtail_sway_y=0.38,
        pigtail_wave_phase=1.6, pigtail_wave_amp=0.16,
    )

    # f22: Tender rain-gutter guiding push forward sending the origami paper swan gliding out into the current!
    gentle_push = dict(crouch_set)
    gentle_push["pelvis_dy"] = -0.062
    gentle_push["pelvis_dz"] = -0.160
    gentle_push["pelvis_pitch"] = -20.0
    gentle_push["spine_pitch"] = -21.0
    gentle_push["head_pitch"] = 16.5
    gentle_push["head_roll"] = -10.0
    gentle_push["hand_l_tgt"] = Vector(( 0.104, -0.368, 0.220))
    gentle_push["hand_r_tgt"] = Vector((-0.104, -0.368, 0.220))
    gentle_push["hand_aim_l"] = Vector((-0.08, -0.95, -0.30))
    gentle_push["hand_aim_r"] = Vector(( 0.08, -0.95, -0.30))
    gentle_push["grip_l"] = 'boat_steer'
    gentle_push["grip_r"] = 'boat_steer'
    gentle_push["pigtail_bounce"] = 0.34
    gentle_push["pigtail_sway_y"] = 0.40

    if u < 0.43:
        # f1..f12: Smooth descent into attentive crouch!
        return blend_pose_dicts(equip_end, crouch_set, ease_in_out_cubic(u / 0.43))
    elif u < 0.61:
        # f13..f17: Delicate soft set-down hold (QA Panel 4 at f15 -> u=0.5185!)
        s = (u - 0.43) / 0.18
        res = dict(crouch_set)
        dip = math.sin(s * math.pi)
        res["hand_l_tgt"] = crouch_set["hand_l_tgt"] + Vector((0.0, -0.008 * dip, -0.012 * dip))
        res["hand_r_tgt"] = crouch_set["hand_r_tgt"] + Vector((0.0, -0.008 * dip, -0.012 * dip))
        return res
    elif u < 0.80:
        # f18..f22: Gentle guiding push forward!
        s = ease_out_cubic((u - 0.61) / 0.19)
        return blend_pose_dicts(crouch_set, gentle_push, s)
    else:
        # f23..f28: Smooth rise into attentive Boat_SteerLoop(0.0)!
        return blend_pose_dicts(gentle_push, steer0, smoothstep((u - 0.80) / 0.20))


# ===========================================================================
# SHARED TARGET CLIP #10 — AN_C11_Pamela_Target_Holens_Trip (22f, non-loop, 12-Kid Safe!)
# Snappy 0.73 s comedic marble slip-trip! Distinct from Manoy's seated knockdown
# and Kikay's ankle-bound hobble — stays UPRIGHT slipping, hopping & catching balance!
# ===========================================================================
def eval_target_holens_trip(u):
    """
    10. AN_C11_Pamela_Target_Holens_Trip (1..22, non-loop -> 0.73 s, proportional=True):
      Steps right onto Pamela's scattered glass holens marbles!
        f1..f7  : Right foot shoots suddenly forward-upward off the concrete in a classic hilarious
                  marble-slip slide, torso pitching sharply backward & arms throwing high overhead windmilling wildly!
                  (QA PANEL 6 at f8 -> u = 7/21 = 0.3333 on witness C09_Manoy -> peak hilarious slip silhouette!)
        f8..f14 : Mid-stumble awkward off-balance hop catching themselves on their back foot (stays upright/stumbling!)
        f15..f22: Quick frantic heel-catch & stomp back to balanced grounded stance (f22 flat soles!)
    """
    # f1: Casual mid-stride step right onto Pamela's scattered glass holens!
    step_onto = dict(
        proportional=True,
        pelvis_dx=0.0, pelvis_dy=-0.012, pelvis_dz=-0.030,
        pelvis_pitch=-4.0, pelvis_roll=2.0, pelvis_yaw=4.0,
        spine_pitch=-4.0, spine_roll=-2.0, spine_yaw=-4.0,
        head_pitch=2.0, head_roll=0.0, head_yaw=0.0,
        clav_lift_l=4.0, clav_lift_r=4.0, clav_fwd_l=4.0, clav_fwd_r=4.0,
        foot_l_xy=( 0.120,  0.056), foot_r_xy=(-0.120, -0.064),
        foot_l_z=0.0, foot_r_z=0.0,
        foot_l_pitch=0.0, foot_r_pitch=0.0,
        foot_l_yaw=10.0, foot_r_yaw=-10.0,
        ball_l_flat=False, ball_r_flat=False,
        knee_l_bias=Vector(( 0.16, -0.38, -0.08)),
        knee_r_bias=Vector((-0.16, -0.38, -0.08)),
        hand_l_tgt=Vector(( 0.205, -0.115, 0.545)),
        elbow_l_off=Vector(( 0.22,  0.18, -0.12)),
        hand_aim_l=Vector(( 0.14, -0.72, -0.68)),
        palm_l=Vector((-0.88, -0.22, -0.22)),
        hand_curl_l=0.30, hand_spread_l=0.34, grip_l='default',
        hand_r_tgt=Vector((-0.205, -0.060, 0.540)),
        elbow_r_off=Vector((-0.22,  0.18, -0.12)),
        hand_aim_r=Vector((-0.14, -0.70, -0.70)),
        palm_r=Vector(( 0.88, -0.22, -0.22)),
        hand_curl_r=0.30, hand_spread_r=0.34, grip_r='default',
        blink_l=0.0, blink_r=0.0,
        pouch_out_deg=5.0, pouch_back_deg=1.0,
        skirt_billow=8.0, skirt_swish_yaw=0.0, skirt_wave_phase=0.0, skirt_wave_amp=1.0,
        pigtail_sway_x=0.0, pigtail_bounce=0.0, pigtail_sway_y=0.08,
        hair_sway_x=0.0, hair_sway_y=0.08,
    )

    # f7..f8 (QA PANEL 6 at f8 -> u=7/21=0.3333!): CLASSIC HILARIOUS MARBLE-SLIP SLIDE PEAK!
    # Right foot SHOOTS FORWARD-UPWARD off the scattered glass marbles, torso pitches SHARPLY BACKWARD,
    # and BOTH ARMS THROW HIGH OVERHEAD WINDMILLING WILDLY!
    slip_peak = dict(
        proportional=True,
        pelvis_dx=0.022, pelvis_dy=0.044, pelvis_dz=-0.056,
        air_lift_z=0.0,
        pelvis_pitch=19.0, pelvis_roll=-9.0, pelvis_yaw=14.0,   # torso pitching SHARPLY BACKWARD!
        spine_pitch=19.0, spine_roll=8.0, spine_yaw=-18.0,
        head_pitch=-20.0, head_roll=14.0, head_yaw=-10.0,       # comical alarmed chin-tuck trying to stay upright!
        clav_lift_l=28.0, clav_lift_r=26.0,
        clav_fwd_l=6.0, clav_fwd_r=-4.0,
        # Left foot firmly planted grounded on asphalt while RIGHT FOOT SHOOTS FORWARD-UPWARD off the marbles!
        foot_l_xy=( 0.134,  0.084), foot_r_xy=(-0.118, -0.282),
        foot_l_z=0.0, foot_r_z=0.145,
        foot_l_pitch=0.0, foot_r_pitch=42.0,                    # right toe kicked high UP & forward off the concrete!
        foot_l_yaw=16.0, foot_r_yaw=-10.0,
        ball_l_flat=False, ball_r_flat=False,
        knee_l_bias=Vector(( 0.18, -0.40, -0.06)),
        knee_r_bias=Vector((-0.18, -0.36, -0.14)),              # classic extended cartoon marble-slip kick (skirt-safe!)
        # BOTH ARMS THROWN HIGH OVERHEAD WINDMILLING WILDLY!
        hand_l_tgt=Vector(( 0.252, -0.032, 0.858)),
        elbow_l_off=Vector(( 0.26,  0.14,  0.04)),
        hand_aim_l=Vector(( 0.56, -0.24,  0.79)),
        palm_l=Vector((-0.34, -0.84,  0.42)),
        hand_curl_l=0.02, hand_spread_l=1.00, grip_l='panic_splay',
        hand_r_tgt=Vector((-0.246, -0.098, 0.842)),
        elbow_r_off=Vector((-0.26,  0.12,  0.04)),
        hand_aim_r=Vector((-0.52, -0.32,  0.79)),
        palm_r=Vector(( 0.34, -0.82,  0.46)),
        hand_curl_r=0.02, hand_spread_r=1.00, grip_r='panic_splay',
        blink_l=0.0, blink_r=0.0,                               # wide-eyed startled panic!
        pouch_out_deg=16.0, pouch_back_deg=-10.0,
        skirt_billow=15.0, skirt_swish_yaw=10.0, skirt_wave_phase=2.2, skirt_wave_amp=3.4,
        pigtail_sway_x=-0.52, pigtail_bounce=0.88, pigtail_sway_y=0.56,
        hair_sway_x=-0.42, hair_sway_y=0.52,
    )

    # f11..f12 (u~0.50): Mid-stumble awkward off-balance hop catching themselves upright on back foot!
    stumble_hop = dict(
        proportional=True,
        pelvis_dx=-0.028, pelvis_dy=0.026, pelvis_dz=-0.064,
        air_lift_z=0.042,                                       # crisp little off-balance hop!
        pelvis_pitch=7.0, pelvis_roll=11.0, pelvis_yaw=-16.0,
        spine_pitch=-6.0, spine_roll=-10.0, spine_yaw=16.0,     # lurching forward frantically fighting gravity!
        head_pitch=-8.0, head_roll=-12.0, head_yaw=10.0,
        clav_lift_l=20.0, clav_lift_r=22.0,
        clav_fwd_l=18.0, clav_fwd_r=14.0,
        foot_l_xy=( 0.140,  0.098), foot_r_xy=(-0.138, -0.092),
        foot_l_z=0.0, foot_r_z=0.072,
        foot_l_pitch=-12.0, foot_r_pitch=14.0,
        foot_l_yaw=18.0, foot_r_yaw=-16.0,
        ball_l_flat=False, ball_r_flat=False,
        knee_l_bias=Vector(( 0.20, -0.38, -0.06)),
        knee_r_bias=Vector((-0.20, -0.38, -0.02)),
        # Arms windmilling briskly forward-outward trying to regain balance!
        hand_l_tgt=Vector(( 0.278, -0.175, 0.725)),
        elbow_l_off=Vector(( 0.28,  0.08, -0.06)),
        hand_aim_l=Vector(( 0.64, -0.72,  0.26)),
        palm_l=Vector((-0.24, -0.34, -0.90)),
        hand_curl_l=0.04, hand_spread_l=0.96, grip_l='panic_splay',
        hand_r_tgt=Vector((-0.268, -0.195, 0.688)),
        elbow_r_off=Vector((-0.28,  0.08, -0.08)),
        hand_aim_r=Vector((-0.62, -0.74,  0.24)),
        palm_r=Vector(( 0.24, -0.34, -0.90)),
        hand_curl_r=0.04, hand_spread_r=0.96, grip_r='panic_splay',
        blink_l=0.25, blink_r=0.25,
        pouch_out_deg=15.0, pouch_back_deg=-6.0,
        skirt_billow=14.0, skirt_swish_yaw=-11.0, skirt_wave_phase=4.0, skirt_wave_amp=3.0,
        pigtail_sway_x=0.56, pigtail_bounce=0.72, pigtail_sway_y=0.44,
        hair_sway_x=0.46, hair_sway_y=0.42,
    )

    # f16..f17 (u~0.74): Quick frantic heel-catch & heavy wide stomp absorbing momentum!
    stomp_catch = dict(
        proportional=True,
        pelvis_dx=-0.012, pelvis_dy=-0.014, pelvis_dz=-0.094,
        air_lift_z=0.0,
        pelvis_pitch=-14.0, pelvis_roll=4.0, pelvis_yaw=-8.0,
        spine_pitch=-12.0, spine_roll=-4.0, spine_yaw=8.0,
        head_pitch=14.0, head_roll=-5.0, head_yaw=4.0,
        clav_lift_l=10.0, clav_lift_r=10.0, clav_fwd_l=14.0, clav_fwd_r=14.0,
        foot_l_xy=( 0.146,  0.072), foot_r_xy=(-0.144, -0.086),
        foot_l_z=0.0, foot_r_z=0.0,
        foot_l_pitch=0.0, foot_r_pitch=0.0,
        foot_l_yaw=16.0, foot_r_yaw=-16.0,
        ball_l_flat=False, ball_r_flat=False,
        knee_l_bias=Vector(( 0.20, -0.39, -0.05)),
        knee_r_bias=Vector((-0.20, -0.39, -0.05)),
        hand_l_tgt=Vector(( 0.258, -0.175, 0.565)),
        elbow_l_off=Vector(( 0.26,  0.14, -0.10)),
        hand_aim_l=Vector(( 0.68, -0.68, -0.26)),
        palm_l=Vector((-0.28, -0.32, -0.90)),
        hand_curl_l=0.14, hand_spread_l=0.72, grip_l='open',
        hand_r_tgt=Vector((-0.252, -0.165, 0.565)),
        elbow_r_off=Vector((-0.26,  0.14, -0.10)),
        hand_aim_r=Vector((-0.68, -0.68, -0.26)),
        palm_r=Vector(( 0.28, -0.32, -0.90)),
        hand_curl_r=0.14, hand_spread_r=0.72, grip_r='open',
        blink_l=0.10, blink_r=0.10,
        pouch_out_deg=11.0, pouch_back_deg=-5.0,
        skirt_billow=11.0, skirt_swish_yaw=4.0, skirt_wave_phase=5.2, skirt_wave_amp=1.8,
        pigtail_sway_x=-0.26, pigtail_bounce=-0.28, pigtail_sway_y=0.24,
        hair_sway_x=-0.22, hair_sway_y=0.22,
    )

    # f22 (u=1.0): Crisp balanced grounded recovery stance (flat soles!)
    balanced_end = dict(step_onto)
    balanced_end["foot_l_xy"] = ( 0.122, -0.044)
    balanced_end["foot_r_xy"] = (-0.122,  0.044)
    balanced_end["pelvis_dy"] = 0.0
    balanced_end["pelvis_dz"] = -0.036

    if u < 0.29:
        # f1..f7: Sudden whip-slip right onto the marbles!
        s = ease_out_cubic(u / 0.29)
        res = blend_pose_dicts(step_onto, slip_peak, s)
        # Windmill circle arc on arms as they fling high overhead!
        ang = s * math.pi
        res["hand_l_tgt"] = res["hand_l_tgt"] + Vector(( 0.045 * math.sin(ang), -0.055 * math.sin(ang), 0.035 * math.sin(ang)))
        res["hand_r_tgt"] = res["hand_r_tgt"] + Vector((-0.045 * math.sin(ang),  0.045 * math.sin(ang), 0.030 * math.sin(ang)))
        return res
    elif u < 0.37:
        # f7..f8: Crisp readable peak slip hang-time (QA Panel 6 at f8 -> u=0.3333!)
        s = (u - 0.29) / 0.08
        res = dict(slip_peak)
        # Continuous wild arm windmill across f7..f8!
        res["hand_l_tgt"] = slip_peak["hand_l_tgt"] + Vector(( 0.016 * s, -0.028 * s,  0.012 * math.sin(s * math.pi)))
        res["hand_r_tgt"] = slip_peak["hand_r_tgt"] + Vector((-0.016 * s, -0.032 * s, -0.012 * s))
        return res
    elif u < 0.56:
        # f9..f12: Mid-stumble awkward off-balance hop!
        s = smoothstep((u - 0.37) / 0.19)
        res = blend_pose_dicts(slip_peak, stumble_hop, s)
        res["air_lift_z"] = 0.052 * math.sin(s * math.pi) + 0.018 * s
        res["foot_l_z"] = max(res["foot_l_z"], 0.105 * math.sin(deg(max(0.0, -res["foot_l_pitch"]))))
        # Windmill arms circling briskly downward-forward!
        res["hand_l_tgt"] = res["hand_l_tgt"] + Vector(( 0.032 * math.sin(s * math.pi), -0.052 * math.sin(s * math.pi), 0.030 * math.sin(s * math.pi)))
        res["hand_r_tgt"] = res["hand_r_tgt"] + Vector((-0.032 * math.sin(s * math.pi), -0.058 * math.sin(s * math.pi), 0.024 * math.sin(s * math.pi)))
        return res
    elif u < 0.76:
        # f13..f17: Frantic heel-catch & wide grounding stomp!
        s = ease_out_cubic((u - 0.56) / 0.20)
        res = blend_pose_dicts(stumble_hop, stomp_catch, s)
        res["air_lift_z"] = max(0.0, lerp(0.018, 0.0, min(1.0, s * 1.5)))
        res["foot_l_pitch"] = lerp(-12.0, 0.0, smoothstep(min(1.0, s * 2.0)))
        res["foot_l_z"] = max(0.0, 0.105 * math.sin(deg(max(0.0, -res["foot_l_pitch"]))))
        return res
    else:
        # f18..f22: Quick snappy rise back to flat balanced stance!
        return blend_pose_dicts(stomp_catch, balanced_end, smoothstep((u - 0.76) / 0.24))


# ---------------------------------------------------------------------------
# Clip Registries & Exportable Evaluator Getters (for Unity multi-kid exporter!)
# Tuple: (action_name, n_frames, eval_fn, is_loop, check_all_frames_grounded)
# ---------------------------------------------------------------------------
PAMELA_CLIPS = [
    ("AN_C11_Pamela_Holens_Equip",        22, eval_holens_equip,        False, True),
    ("AN_C11_Pamela_Holens_HoldLoop",     48, eval_holens_hold_loop,    True,  True),
    ("AN_C11_Pamela_Holens_SpillCast",    28, eval_holens_spill_cast,   False, True),
    ("AN_C11_Pamela_Patintero_Equip",     22, eval_patintero_equip,     False, True),
    ("AN_C11_Pamela_Patintero_HoldLoop",  48, eval_patintero_hold_loop, True,  True),
    ("AN_C11_Pamela_Patintero_DrawCast",  32, eval_patintero_draw_cast, False, True),
    ("AN_C11_Pamela_Boat_Equip",          22, eval_boat_equip,          False, True),
    ("AN_C11_Pamela_Boat_Launch",         28, eval_boat_launch,         False, True),
    ("AN_C11_Pamela_Boat_SteerLoop",      48, eval_boat_steer_loop,     True,  True),
]

TARGET_CLIPS = [
    ("AN_C11_Pamela_Target_Holens_Trip",  22, eval_target_holens_trip,  False, False),
]


def get_pamela_action_evaluators():
    """Return {action_name: (n_frames, eval_fn, is_loop)} for all 9 C11_Pamela hero skill clips."""
    return {name: (n_f, fn, loop) for name, n_f, fn, loop, _ in PAMELA_CLIPS}


def get_shared_target_evaluators():
    """Return {action_name: (n_frames, eval_fn, is_loop)} for shared target clip portable to all 12 Youngstars."""
    return {name: (n_f, fn, loop) for name, n_f, fn, loop, _ in TARGET_CLIPS}


# ---------------------------------------------------------------------------
# Baking + Programmatic Self-QA Engine (Incl. Twin Pigtail, Hair, Skirt & Floor Audit!)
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


def _extract_hair_indices(mesh):
    if mesh is None or not mesh.vertex_groups:
        return []
    vg_names = {vg.index: vg.name for vg in mesh.vertex_groups}
    return [
        v.index for v in mesh.data.vertices
        if sum(g.weight for g in v.groups if vg_names[g.group].startswith("hair_") and vg_names[g.group] != "hair_root") > 0.45
    ]


def _extract_pigtail_indices(mesh):
    """Extract lower twin pigtail vertices (pigtail_l/r_02..04) that swing near neck/shoulders."""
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
    """
    Measure minimum signed clearance of C11_Pamela's twin pigtail vertices (`02..04`) outside
    her neck & shoulder core capsules! Positive means ZERO clipping into neck/shoulders/chest!
    """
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
        f"  [QA] {action_name:38s} | {n_frames:2d}f | sc={scale_fc} | seam={seam_max:.6f}m | "
        f"wrTw={max_wrist_twist_deg:4.1f}d | elbMax={max_elbow_angle_deg:5.1f}d | "
        f"knee=[{min_knee_bend_deg:5.1f},{max_knee_angle_deg:5.1f}]d | "
        f"sole={standing_min_z_err:.4f}m | minZ={worst_floor_pen:+.4f}m(f{worst_pen_frame}){extra_str}"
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
    if min_hair_back_m is not None:
        assert min_hair_back_m >= 0.002, f"FAIL: {action_name} hair clipped forward toward chest ({min_hair_back_m*1000.0:+.1f}mm < +2mm)!"
    if min_pigtail_clr_m is not None:
        assert min_pigtail_clr_m >= 0.002, f"FAIL: {action_name} pigtail clipped into neck/shoulder ({min_pigtail_clr_m*1000.0:+.1f}mm < +2mm)!"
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
# Stylized Filipino Showcase Props for C11_Pamela QA Contact Sheet (COL_Props_Pamela)
#   1. Cat's-Eye Glass Holens Marbles (Palm Cluster + Fanning Scatter Arc + Floor Slip Cluster)
#   2. Street-Chalk Stick + Glowing Traced Patintero Guard Line + Chalk Dust Sparks
#   3. Folded Origami Bangkang Papel Swan Boat + Subtle Rain-Gutter Water Ripples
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


def _add_tube_along_points(bm, pts, radius, segs=10, mat_idx=0, closed=False):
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
            co = p + (u_ax * math.cos(a) + v_ax * math.sin(a)) * radius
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


def _add_catseye_marble(bm, center, rad, mat_idx):
    """Add a glossy glass cat's-eye holens marble sphere at `center`."""
    ret = bmesh.ops.create_uvsphere(
        bm, u_segments=14, v_segments=10, radius=rad,
        matrix=Matrix.Translation(center),
    )
    for v in ret["verts"]:
        for f in v.link_faces:
            f.smooth = True
            f.material_index = mat_idx


def build_holens_palm_cluster(col_props, marble_mats):
    """Build glistening cluster of 5 colorful cat's-eye holens marbles resting cleanly in Pamela's cupped palm."""
    root = bpy.data.objects.new("PROP_Holens_Palm_Root", None)
    root.empty_display_type = 'PLAIN_AXES'
    root.empty_display_size = 0.03
    link_exclusively(root, col_props)

    bm = bmesh.new()
    r = HOLENS_MARBLE_RAD
    offsets = [
        (Vector(( 0.000,  0.000, r * 1.00)), 0),
        (Vector(( r * 1.65,  r * 0.55, r * 1.12)), 1),
        (Vector((-r * 1.60,  r * 0.65, r * 1.12)), 2),
        (Vector(( r * 0.85, -r * 1.50, r * 1.16)), 3),
        (Vector((-r * 0.90, -r * 1.45, r * 1.16)), 4),
    ]
    for off, m_i in offsets:
        _add_catseye_marble(bm, off, r, m_i)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("SM_Prop_Holens_Palm")
    bm.to_mesh(me)
    bm.free()
    for m in marble_mats:
        me.materials.append(m)
    ob = bpy.data.objects.new("SM_Prop_Holens_Palm", me)
    link_exclusively(ob, col_props)
    ob.parent = root
    return root


def build_dynamic_mesh_prop(name, col_props, materials):
    me = bpy.data.meshes.new(name)
    for m in materials:
        me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    link_exclusively(ob, col_props)
    return ob


def build_origami_swan_boat(col_props):
    """
    Build Pamela's iconic folded origami Bangkang Papel Swan Boat!
    Bottom keel sits squarely at Z = 0.000 m, facing -Y (gliding forward down the street!),
    with crisp faceted paper hull, raised folded origami wings, and graceful arching swan neck/head!
    """
    mat_paper = make_principled_mat("MAT_Boat_OrigamiWhite", (0.97, 0.96, 0.93), roughness=0.42, coat=0.12)
    mat_sky   = make_principled_mat("MAT_Boat_SkyCrease",    (0.16, 0.68, 0.96), roughness=0.32, coat=0.22)
    mat_gold  = make_principled_mat("MAT_Boat_GoldBeak",     (0.98, 0.72, 0.10), roughness=0.28, coat=0.35)
    mat_rip   = make_principled_mat("MAT_Boat_WaterRipple",  (0.32, 0.84, 0.98), roughness=0.18, emission_color=(0.35, 0.88, 1.0), emission_strength=0.65)

    root = bpy.data.objects.new("PROP_SwanBoat_Root", None)
    root.empty_display_type = 'PLAIN_AXES'
    root.empty_display_size = 0.04
    link_exclusively(root, col_props)

    bm = bmesh.new()
    # Clean symmetric faceted origami boat hull (Z=0.000 keel bottom -> Z=0.044 gunwales, -Y is bow!)
    v_keel_bow   = bm.verts.new(( 0.000, -0.092, 0.006))
    v_keel_mid   = bm.verts.new(( 0.000,  0.000, 0.000))
    v_keel_stern = bm.verts.new(( 0.000,  0.090, 0.008))

    v_gun_l_f = bm.verts.new(( 0.048, -0.036, 0.042))
    v_gun_l_b = bm.verts.new(( 0.046,  0.038, 0.042))
    v_gun_r_f = bm.verts.new((-0.048, -0.036, 0.042))
    v_gun_r_b = bm.verts.new((-0.046,  0.038, 0.042))

    v_bow_tip   = bm.verts.new(( 0.000, -0.106, 0.048))
    v_stern_tip = bm.verts.new(( 0.000,  0.112, 0.072))  # upturned origami swan tail!
    v_deck_c    = bm.verts.new(( 0.000,  0.002, 0.022))

    hull_faces = [
        # Left outer hull
        (v_keel_bow, v_bow_tip, v_gun_l_f),
        (v_keel_bow, v_gun_l_f, v_keel_mid),
        (v_keel_mid, v_gun_l_f, v_gun_l_b),
        (v_keel_mid, v_gun_l_b, v_keel_stern),
        (v_keel_stern, v_gun_l_b, v_stern_tip),
        # Right outer hull
        (v_keel_bow, v_gun_r_f, v_bow_tip),
        (v_keel_bow, v_keel_mid, v_gun_r_f),
        (v_keel_mid, v_gun_r_b, v_gun_r_f),
        (v_keel_mid, v_keel_stern, v_gun_r_b),
        (v_keel_stern, v_stern_tip, v_gun_r_b),
        # Crisp folded interior paper pocket
        (v_bow_tip, v_deck_c, v_gun_l_f),
        (v_gun_l_f, v_deck_c, v_gun_l_b),
        (v_gun_l_b, v_deck_c, v_stern_tip),
        (v_bow_tip, v_gun_r_f, v_deck_c),
        (v_gun_r_f, v_gun_r_b, v_deck_c),
        (v_gun_r_b, v_stern_tip, v_deck_c),
    ]
    for verts in hull_faces:
        f = bm.faces.new(verts)
        f.smooth = False
        f.material_index = 0

    # Two crisp raised folded origami swan wings flanking the hull (with sky-blue inner crease!)
    for sgn in (1.0, -1.0):
        w0 = bm.verts.new((sgn * 0.016, -0.024, 0.026))
        w1 = bm.verts.new((sgn * 0.016,  0.044, 0.032))
        w2 = bm.verts.new((sgn * 0.068,  0.032, 0.088))
        w3 = bm.verts.new((sgn * 0.056, -0.018, 0.072))
        w_in0 = bm.verts.new((sgn * 0.011, -0.022, 0.026))
        w_in1 = bm.verts.new((sgn * 0.011,  0.042, 0.032))
        w_in2 = bm.verts.new((sgn * 0.062,  0.030, 0.086))
        w_in3 = bm.verts.new((sgn * 0.050, -0.016, 0.070))
        if sgn > 0:
            fw_out = bm.faces.new((w0, w1, w2, w3))
            fw_in  = bm.faces.new((w_in3, w_in2, w_in1, w_in0))
            fw_top = bm.faces.new((w3, w2, w_in2, w_in3))
        else:
            fw_out = bm.faces.new((w3, w2, w1, w0))
            fw_in  = bm.faces.new((w_in0, w_in1, w_in2, w_in3))
            fw_top = bm.faces.new((w_in3, w_in2, w2, w3))
        fw_out.material_index = 0
        fw_in.material_index  = 1
        fw_top.material_index = 1

    # Graceful folded origami swan neck rising from the bow & golden triangular beak!
    neck_pts = [
        (0.000, -0.062, 0.032, 0.014),
        (0.000, -0.082, 0.068, 0.012),
        (0.000, -0.078, 0.104, 0.010),
        (0.000, -0.098, 0.114, 0.011),
    ]
    n_rings = []
    for cx, cy, cz, rad in neck_pts:
        ring = [
            bm.verts.new((cx + rad, cy, cz)),
            bm.verts.new((cx, cy - rad * 1.15, cz)),
            bm.verts.new((cx - rad, cy, cz)),
            bm.verts.new((cx, cy + rad * 1.15, cz)),
        ]
        n_rings.append(ring)
    for i in range(len(n_rings) - 1):
        for j in range(4):
            nj = (j + 1) % 4
            f = bm.faces.new((n_rings[i][j], n_rings[i][nj], n_rings[i + 1][nj], n_rings[i + 1][j]))
            f.smooth = False
            f.material_index = 0

    # Sharp golden folded beak pointing forward (-Y)
    v_beak_tip = bm.verts.new((0.0, -0.128, 0.106))
    for j in range(4):
        nj = (j + 1) % 4
        fb = bm.faces.new((n_rings[-1][j], n_rings[-1][nj], v_beak_tip))
        fb.smooth = False
        fb.material_index = 2

    # Sky-blue origami crease accent ribbon along bow keel
    ribbon_pts = [
        Vector(( 0.048, -0.036, 0.044)),
        Vector(( 0.000, -0.106, 0.050)),
        Vector((-0.048, -0.036, 0.044)),
    ]
    _add_tube_along_points(bm, ribbon_pts, radius=2.2 * MM, segs=6, mat_idx=1, closed=False)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("SM_Prop_SwanBoat")
    bm.to_mesh(me)
    bm.free()
    for m in (mat_paper, mat_sky, mat_gold):
        me.materials.append(m)
    ob = bpy.data.objects.new("SM_Prop_SwanBoat", me)
    link_exclusively(ob, col_props)
    ob.parent = root

    # Separate optional smooth curved rain-gutter water-ripple arcs for Boat_SteerLoop!
    bm_r = bmesh.new()
    for k, (dy_off, rx, ry, rad_t) in enumerate((
        (0.010, 0.115, 0.145, 2.8 * MM),
        (0.045, 0.160, 0.195, 2.4 * MM),
        (0.085, 0.205, 0.245, 2.0 * MM),
    )):
        pts = []
        n_arc = 24
        for i in range(n_arc):
            # Smooth graceful curved semi-elliptical water ripple wrapping bow & sides!
            t = i / float(n_arc - 1)
            a = lerp(-0.82 * math.pi, 0.82 * math.pi, t)
            pts.append(Vector((rx * math.sin(a), dy_off - ry * math.cos(a), 0.003)))
        _add_tube_along_points(bm_r, pts, radius=rad_t, segs=6, mat_idx=0, closed=False)
    bmesh.ops.recalc_face_normals(bm_r, faces=bm_r.faces)
    me_r = bpy.data.meshes.new("SM_Prop_Boat_Wake")
    bm_r.to_mesh(me_r)
    bm_r.free()
    me_r.materials.append(mat_rip)
    ob_r = bpy.data.objects.new("SM_Prop_Boat_Wake", me_r)
    link_exclusively(ob_r, col_props)
    ob_r.parent = root

    return root, ob_r


def set_hierarchy_visible(root_obj, visible):
    if root_obj is None:
        return
    root_obj.hide_viewport = not visible
    root_obj.hide_render = not visible
    for ch in root_obj.children:
        set_hierarchy_visible(ch, visible)


def place_holens_in_palm(palm_root, arm):
    """Seat glistening handful of cat's-eye holens marbles squarely inside Pamela's upturned cupped right palm."""
    pb_r = arm.pose.bones["hand_r"]
    pb_m = arm.pose.bones["middle_01_r"]
    p_mid = lerp_vec(arm.matrix_world @ pb_r.head, arm.matrix_world @ pb_m.tail, 0.56)
    palm_root.location = p_mid + Vector((0.008, -0.008, 0.018))
    palm_root.rotation_euler = Euler((deg(4.0), deg(-10.0), deg(12.0)), 'XYZ')


def update_holens_fan_scatter(fan_obj, arm):
    """Build dynamic fanning scatter arc of 13 gleaming cat's-eye holens marbles flying out from Pamela's open right hand!"""
    pb_r = arm.pose.bones["hand_r"]
    mr = arm.matrix_world @ pb_r.matrix
    origin = mr.translation + mr.to_3x3().col[1].normalized() * 0.055

    bm = bmesh.new()
    # Natural curved parabolic fanning marble scatter (ZERO rigid rod/stick trails!)
    specs = [
        # (dx, dy, dz, rad_scale, mat_idx)
        ( 0.020, -0.068, -0.012, 1.02, 0),
        (-0.048, -0.095, -0.032, 1.02, 1),
        ( 0.088, -0.118, -0.044, 1.02, 2),
        (-0.118, -0.168, -0.092, 1.06, 3),
        ( 0.008, -0.188, -0.105, 1.06, 4),
        ( 0.145, -0.205, -0.125, 1.06, 0),
        (-0.195, -0.258, -0.198, 1.12, 1),
        (-0.055, -0.285, -0.228, 1.12, 2),
        ( 0.098, -0.302, -0.248, 1.12, 3),
        ( 0.228, -0.312, -0.282, 1.12, 4),
        (-0.155, -0.375, -0.420, 1.16, 0),
        ( 0.025, -0.405, -0.460, 1.16, 3),
        ( 0.185, -0.390, -0.450, 1.16, 1),
    ]
    for dx, dy, dz, rs, m_i in specs:
        p = origin + Vector((dx, dy, dz))
        p.z = max(HOLENS_MARBLE_RAD * rs, p.z)
        _add_catseye_marble(bm, p, HOLENS_MARBLE_RAD * rs, m_i)
        # Tiny sparkling glass highlight glint floating gently near top-flight marbles!
        if p.z > 0.14:
            ret_g = bmesh.ops.create_icosphere(
                bm, subdivisions=1, radius=3.6 * MM,
                matrix=Matrix.Translation(lerp_vec(p, origin, 0.18) + Vector((0.0, 0.0, 0.008))),
            )
            for v in ret_g["verts"]:
                for f in v.link_faces:
                    f.material_index = 5

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(fan_obj.data)
    bm.free()
    fan_obj.data.update()


def update_patintero_chalk_and_line(chalk_obj, arm):
    """Build authentic Filipino street-chalk stick gripped snugly in Pamela's low sweeping fingertips + glowing Patintero line!"""
    pb_idx = arm.pose.bones["index_03_r"]
    pb_thm = arm.pose.bones["thumb_03_r"]
    grip_p = lerp_vec(arm.matrix_world @ pb_idx.tail, arm.matrix_world @ pb_thm.tail, 0.5)

    # Chalk tip touches asphalt cleanly right below her sweeping fingertips, shaft runs snugly THROUGH her pinch grip (ZERO gap!)
    tip_p = Vector((grip_p.x - 0.010, grip_p.y - 0.018, 0.006))
    stick_dir = (grip_p - tip_p).normalized()
    dist_tip_to_grip = (grip_p - tip_p).length
    top_p = tip_p + stick_dir * (dist_tip_to_grip + 0.026)

    bm = bmesh.new()
    # 1. Crisp chunky pastel-cyan street-chalk stick gripped cleanly between fingers touching the asphalt!
    _add_tube_along_points(bm, [tip_p, top_p], radius=8.2 * MM, segs=12, mat_idx=0, closed=False)

    # 2. Freshly traced bright Patintero chalk guard line extending from left (+X) right up to her chalk tip!
    n_seg = 24
    x_start = 0.54
    x_end = tip_p.x
    line_pts = []
    for i in range(n_seg):
        t = i / float(n_seg - 1)
        x = lerp(x_start, x_end, t)
        y = tip_p.y + 0.010 * math.sin(t * math.pi)
        line_pts.append(Vector((x, y, 0.005)))
    _add_tube_along_points(bm, line_pts, radius=11.0 * MM, segs=8, mat_idx=1, closed=False)
    for dy_o in (-0.018, 0.018):
        pts_o = [p + Vector((0.0, dy_o, -0.001)) for p in line_pts]
        _add_tube_along_points(bm, pts_o, radius=3.5 * MM, segs=6, mat_idx=2, closed=False)

    # 3. Delicate soft chalk-dust puff sparks trailing behind the sweeping chalk tip!
    for dx_s, dy_s, dz_s, rad_s in (
        (0.032,  0.008, 0.018, 7.0 * MM),
        (0.068, -0.012, 0.032, 5.5 * MM),
        (0.106,  0.010, 0.024, 4.5 * MM),
        (0.142, -0.006, 0.016, 3.8 * MM),
    ):
        ret = bmesh.ops.create_icosphere(
            bm, subdivisions=1, radius=rad_s,
            matrix=Matrix.Translation(tip_p + Vector((dx_s, dy_s, dz_s))),
        )
        for v in ret["verts"]:
            for f in v.link_faces:
                f.material_index = 2

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(chalk_obj.data)
    bm.free()
    chalk_obj.data.update()


def update_target_slip_marbles(slip_obj, wit_arm):
    """Scatter 14 gleaming cat's-eye holens marbles right on the concrete under the slipping witness's kicking foot!"""
    base_x = wit_arm.location.x
    p_fr = wit_arm.matrix_world @ wit_arm.pose.bones["foot_r"].head
    cx = lerp(base_x - 0.11, p_fr.x, 0.60)
    cy = p_fr.y + 0.055

    bm = bmesh.new()
    r = HOLENS_MARBLE_RAD * 1.18
    spots = [
        ( 0.000,  0.000, 0), (-0.054, -0.042, 1), ( 0.060, -0.046, 2),
        (-0.092,  0.046, 3), ( 0.044,  0.072, 4), (-0.018, -0.102, 0),
        ( 0.118, -0.010, 1), (-0.132, -0.078, 2), ( 0.092,  0.096, 3),
        (-0.046,  0.112, 4), ( 0.148, -0.088, 0), (-0.168,  0.016, 1),
        ( 0.012, -0.158, 3), (-0.098, -0.142, 4),
    ]
    for dx, dy, m_i in spots:
        _add_catseye_marble(bm, Vector((cx + dx, cy + dy, r)), r, m_i)
    # Two lively airborne marbles kicked spinning off the slipping flip-flop!
    for off_air, m_i in ((Vector((-0.072, -0.095, 0.068)), 0), (Vector((0.062, -0.125, 0.052)), 4)):
        _add_catseye_marble(bm, Vector((cx, cy, 0.0)) + off_air, r * 0.96, m_i)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(slip_obj.data)
    bm.free()
    slip_obj.data.update()


# ---------------------------------------------------------------------------
# Studio Barangay Sunlight Stage & EEVEE 2x3 QA Contact Sheet Renderer
# ---------------------------------------------------------------------------
def setup_studio_stage_and_lighting():
    col_stage = get_or_create_collection("COL_Stage_Lighting")

    old_floor = bpy.data.objects.get("SM_Showcase_Floor")
    if old_floor:
        bpy.data.objects.remove(old_floor, do_unlink=True)
    me = bpy.data.meshes.new("SM_Showcase_Floor")
    s = 14.0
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
    checker.inputs["Scale"].default_value = 52.0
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
    '+': ["00000","00100","00100","11111","00100","00100","00000"],
    '/': ["00001","00010","00010","00100","01000","01000","10000"],
    ':': ["00000","00100","00100","00000","00100","00100","00000"],
    "'": ["00100","00100","01000","00000","00000","00000","00000"],
    ' ': ["00000","00000","00000","00000","00000","00000","00000"],
}


def draw_label_bar(img_rgba, text, scale=2):
    """Overlay crisp dark header banner + bold white label text + Pamela's swan-sky-to-coral accent strip."""
    h, w, _ = img_rgba.shape
    bar_h = 38
    bg = np.array([0.07, 0.10, 0.16, 1.0], dtype=np.float32)
    img_rgba[h - bar_h:h, :, :3] = img_rgba[h - bar_h:h, :, :3] * 0.22 + bg[:3] * 0.78
    img_rgba[h - bar_h:h, :, 3] = 1.0
    # Signature Pamela origami sky-blue -> pearl-cyan -> warm coral-gold gradient accent!
    t = np.linspace(0.0, 1.0, w, dtype=np.float32)
    r_col = np.clip(0.18 * (1.0 - t) + 0.98 * t, 0.0, 1.0)
    g_col = np.clip(0.76 * (1.0 - t) + 0.62 * t, 0.0, 1.0)
    b_col = np.clip(0.98 * (1.0 - t) + 0.42 * t, 0.0, 1.0)
    img_rgba[h - bar_h:h - bar_h + 2, :, 0] = r_col
    img_rgba[h - bar_h:h - bar_h + 2, :, 1] = g_col
    img_rgba[h - bar_h:h - bar_h + 2, :, 2] = b_col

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


def append_witness_kid(kid, blend_path, stage_x, col_target):
    """Append a clean Youngstar witness (LOD0 + waist rope + ammo pouch) at X=stage_x for Target QA Panel 6."""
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


def render_qa_contact_sheet(pam_arm, pam_mesh, props_dict, out_png=QA_BRAIN_PNG):
    """Render sunlit 2x3 EEVEE QA contact sheet covering all 6 required Pamela hero & target frames."""
    col_stage = get_or_create_collection("COL_Stage_Lighting")
    col_wit   = get_or_create_collection("COL_Witness_Temp")

    # Append crisp witness C09_Manoy for Panel 6 (Target Holens Marble Slip-Trip at f8!)
    wit_arm, wit_mesh, wit_objs = append_witness_kid("C09_Manoy", MANOY_BLEND, WITNESS_STAGE_X, col_wit)
    wb = sorted(b.name for b in wit_arm.data.bones)
    wit_act = bake_canonical_action(wit_arm, wit_mesh, "_TMP_WIT_HOLENS_TRIP", 22, eval_target_holens_trip, wb)
    wit_arm.animation_data.action = wit_act

    cam_data = bpy.data.cameras.new("CAM_Pamela_QA")
    cam_data.lens = 50.0
    cam_obj = bpy.data.objects.new("CAM_Pamela_QA", cam_data)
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

    holens_palm = props_dict["holens_palm"]
    holens_fan  = props_dict["holens_fan"]
    chalk_line  = props_dict["chalk_line"]
    swan_boat   = props_dict["swan_boat"]
    boat_wake   = props_dict["boat_wake"]
    slip_marb   = props_dict["slip_marbles"]
    slingshot_root = bpy.data.objects.get("SOCKET_Slingshot_L")

    # 6 required QA panels: (label, action_name, frame, cam_loc, cam_tgt, mode)
    panels = [
        ("1. Holens HoldLoop (f12)",             "AN_C11_Pamela_Holens_HoldLoop",     12, ( 0.94, -1.98, 0.76), (-0.02, -0.05, 0.52), "holens_hold"),
        ("2. Holens SpillCast (f13)",            "AN_C11_Pamela_Holens_SpillCast",    13, ( 1.16, -2.02, 0.76), (-0.02, -0.14, 0.50), "holens_spill"),
        ("3. Patintero Low Chalk Sweep (f16)",   "AN_C11_Pamela_Patintero_DrawCast",  16, (-0.64, -2.06, 0.72), ( 0.04, -0.14, 0.40), "patintero_draw"),
        ("4. Boat Crouch Launch (f15)",          "AN_C11_Pamela_Boat_Launch",         15, ( 1.18, -1.96, 0.68), ( 0.00, -0.16, 0.42), "boat_launch"),
        ("5. Boat SteerLoop (f12)",              "AN_C11_Pamela_Boat_SteerLoop",      12, ( 1.18, -2.12, 0.74), ( 0.00, -0.20, 0.40), "boat_steer"),
        ("6. Target Holens Slip-Trip (f8)",      "AN_C11_Pamela_Target_Holens_Trip",   8,
         (WITNESS_STAGE_X + 1.38, -1.98, 0.76), (WITNESS_STAGE_X - 0.02, -0.06, 0.54), "target_trip"),
    ]

    tmp_dir = tempfile.mkdtemp(prefix="pamela_qa_")
    rendered_arrays = []

    lod_hide = (
        "C11_Pamela_LOD1", "C11_Pamela_LOD2",
        "SM_WaistRope_C11_Pamela_LOD1", "SM_WaistRope_C11_Pamela_LOD2",
        "SM_Prop_AmmoPouch_LOD1", "SM_Prop_AmmoPouch_LOD2",
        "SM_Prop_Slingshot_LOD0", "SM_Prop_Slingshot_LOD1", "SM_Prop_Slingshot_LOD2",
    )

    for idx, (label, act_name, frame, cam_loc, cam_tgt, mode) in enumerate(panels):
        for p_obj in (holens_palm, holens_fan, chalk_line, swan_boat, boat_wake, slip_marb):
            set_hierarchy_visible(p_obj, False)
        for o in wit_objs:
            o.hide_viewport = True
            o.hide_render = True

        is_hero = mode != "target_trip"
        set_hierarchy_visible(pam_arm, is_hero)
        if slingshot_root is not None:
            set_hierarchy_visible(slingshot_root, False)
        for lod_n in lod_hide:
            ob_l = bpy.data.objects.get(lod_n)
            if ob_l:
                ob_l.hide_viewport = True
                ob_l.hide_render = True

        if is_hero:
            pam_arm.animation_data.action = bpy.data.actions[act_name]
            sk_act = bpy.data.actions.get(f"SK_{act_name}")
            if sk_act and pam_mesh.data.shape_keys and pam_mesh.data.shape_keys.animation_data:
                pam_mesh.data.shape_keys.animation_data.action = sk_act
            sc.frame_set(frame)
            bpy.context.view_layer.update()

            if mode == "holens_hold":
                place_holens_in_palm(holens_palm, pam_arm)
                set_hierarchy_visible(holens_palm, True)
            elif mode == "holens_spill":
                update_holens_fan_scatter(holens_fan, pam_arm)
                set_hierarchy_visible(holens_fan, True)
            elif mode == "patintero_draw":
                update_patintero_chalk_and_line(chalk_line, pam_arm)
                set_hierarchy_visible(chalk_line, True)
            elif mode == "boat_launch":
                # Origami swan boat resting cleanly at Z=0.000m right between Pamela's gently cupping crouched hands!
                pl = pam_arm.matrix_world @ pam_arm.pose.bones["hand_l"].head
                pr = pam_arm.matrix_world @ pam_arm.pose.bones["hand_r"].head
                mid = lerp_vec(pl, pr, 0.5)
                swan_boat.scale = Vector((1.12, 1.12, 1.12))
                swan_boat.location = Vector((mid.x, mid.y - 0.032, 0.0))
                swan_boat.rotation_euler = Euler((0.0, 0.0, deg(4.0)), 'XYZ')
                set_hierarchy_visible(swan_boat, True)
                set_hierarchy_visible(boat_wake, False)
            elif mode == "boat_steer":
                # Origami swan boat gliding gracefully forward ahead of Pamela's steering hands w/ smooth curved ripples!
                swan_boat.scale = Vector((1.12, 1.12, 1.12))
                swan_boat.location = Vector((0.025, -0.490, 0.0))
                swan_boat.rotation_euler = Euler((0.0, 0.0, deg(-12.0)), 'XYZ')
                set_hierarchy_visible(swan_boat, True)
                set_hierarchy_visible(boat_wake, True)
        else:
            for o in wit_objs:
                o.hide_viewport = False
                o.hide_render = False
            wit_arm.animation_data.action = bpy.data.actions["_TMP_WIT_HOLENS_TRIP"]
            sk_w = bpy.data.actions.get("SK__TMP_WIT_HOLENS_TRIP")
            if sk_w and wit_mesh.data.shape_keys and wit_mesh.data.shape_keys.animation_data:
                wit_mesh.data.shape_keys.animation_data.action = sk_w
            sc.frame_set(frame)
            bpy.context.view_layer.update()
            update_target_slip_marbles(slip_marb, wit_arm)
            set_hierarchy_visible(slip_marb, True)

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

    # Restore Pamela visibility cleanly
    set_hierarchy_visible(pam_arm, True)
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
    im_s = bpy.data.images.new("Pamela_QA_Sheet", cols * pw, rows * ph, alpha=True)
    im_s.pixels.foreach_set(sheet.ravel())
    im_s.filepath_raw = out_png
    im_s.file_format = 'PNG'
    im_s.save()
    bpy.data.images.remove(im_s)
    if os.path.abspath(out_png) != os.path.abspath(QA_LOCAL_PNG):
        os.makedirs(os.path.dirname(QA_LOCAL_PNG), exist_ok=True)
        shutil.copy2(out_png, QA_LOCAL_PNG)
    print(f"[QA SHEET] Rendered 2x3 sunlit EEVEE contact sheet -> {out_png} ({cols*pw}x{rows*ph})")

    # Clean up temporary witness objects & actions so C11_Pamela_AllSkills_Animations.blend stays 100% pure Pamela!
    for act_rm in ("_TMP_WIT_HOLENS_TRIP", "SK__TMP_WIT_HOLENS_TRIP"):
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
    """Verify Target_Holens_Trip across ALL 6 portability Youngstar rigs (Jopay, Oriang, Kikay, Tere, Pamela, Paeng) + witness Manoy!"""
    print("\n--- Cross-Checking Shared Target Clip (Holens_Trip) Across 7 Youngstar Rigs ---")
    test_rigs = [
        ("C04_Jopay",  JOPAY_BLEND),   # Shortest legs & arms (armL=0.227m, 84 bones)
        ("C05_Oriang", ORIANG_BLEND),  # Tallest legs + 25-bone 3-seg skirt + hip bag (109 bones)
        ("C07_Kikay",  KIKAY_BLEND),   # 98-bone 2-seg pleated skirt + tallest shoulders
        ("C10_Tere",   TERE_BLEND),    # 102-bone long hair (21 hair bones) + pouch
        ("C11_Pamela", PAMELA_BLEND),  # 91-bone twin 4-seg pigtails + pouch
        ("C06_Paeng",  PAENG_BLEND),   # 81 canonical bones
        ("C09_Manoy",  MANOY_BLEND),   # 81 canonical bones (QA Panel 6 witness!)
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


def build_all_pamela_props(col_props):
    # Gleaming cat's-eye glass holens marble materials (clear-coated jewel tones!)
    mat_m_turq  = make_principled_mat("MAT_Holens_Turquoise", (0.06, 0.84, 0.90), roughness=0.06, coat=1.0, emission_color=(0.06, 0.86, 0.92), emission_strength=0.28)
    mat_m_emr   = make_principled_mat("MAT_Holens_Emerald",   (0.10, 0.86, 0.36), roughness=0.06, coat=1.0, emission_color=(0.10, 0.86, 0.38), emission_strength=0.25)
    mat_m_cobl  = make_principled_mat("MAT_Holens_Cobalt",    (0.12, 0.42, 0.98), roughness=0.06, coat=1.0, emission_color=(0.14, 0.44, 0.98), emission_strength=0.28)
    mat_m_ruby  = make_principled_mat("MAT_Holens_Ruby",      (0.96, 0.16, 0.38), roughness=0.06, coat=1.0, emission_color=(0.96, 0.18, 0.40), emission_strength=0.26)
    mat_m_ambr  = make_principled_mat("MAT_Holens_Amber",     (0.99, 0.74, 0.08), roughness=0.06, coat=1.0, emission_color=(0.99, 0.76, 0.10), emission_strength=0.28)
    mat_m_spark = make_principled_mat("MAT_Holens_Spark",     (0.98, 0.99, 1.00), roughness=0.10, emission_color=(0.92, 0.98, 1.00), emission_strength=0.85)
    marble_mats = [mat_m_turq, mat_m_emr, mat_m_cobl, mat_m_ruby, mat_m_ambr, mat_m_spark]

    # Street-chalk & glowing Patintero guard line materials
    mat_chalk   = make_principled_mat("MAT_Patintero_ChalkStick", (0.86, 0.96, 1.00), roughness=0.72)
    mat_line    = make_principled_mat("MAT_Patintero_ChalkLine",  (0.74, 0.95, 1.00), roughness=0.60, emission_color=(0.56, 0.92, 1.00), emission_strength=0.65)
    mat_dust    = make_principled_mat("MAT_Patintero_ChalkDust",  (0.95, 0.99, 1.00), roughness=0.75, emission_color=(0.86, 0.96, 1.00), emission_strength=0.45)

    swan_boat, boat_wake = build_origami_swan_boat(col_props)
    return {
        "holens_palm":  build_holens_palm_cluster(col_props, marble_mats[:5]),
        "holens_fan":   build_dynamic_mesh_prop("SM_Prop_Holens_FanScatter", col_props, marble_mats),
        "chalk_line":   build_dynamic_mesh_prop("SM_Prop_Patintero_ChalkLine", col_props, [mat_chalk, mat_line, mat_dust]),
        "swan_boat":    swan_boat,
        "boat_wake":    boat_wake,
        "slip_marbles": build_dynamic_mesh_prop("SM_Prop_Holens_SlipCluster", col_props, marble_mats),
    }


def run(render_qa=True, out_qa_png=QA_BRAIN_PNG):
    print("\n===============================================================================")
    print("  C11_PAMELA (CONTROLLER — HOLENS / PATINTERO / BANGKANG PAPEL) 10-CLIP SUITE")
    print("===============================================================================")

    # 1. Cross-check shared target clip across 7 Youngstar rigs FIRST
    portability_reports = cross_check_shared_target_rigs()

    # 2. Open C11_Pamela.blend cleanly
    bpy.ops.wm.open_mainfile(filepath=PAMELA_BLEND)
    bpy.context.scene.render.fps = FPS
    bpy.context.scene.render.fps_base = 1.0

    pam_arm  = bpy.data.objects["C11_Pamela_Armature"]
    pam_mesh = bpy.data.objects["C11_Pamela_LOD0"]
    pam_bones = sorted(b.name for b in pam_arm.data.bones)
    print(f"\n[RIG] C11_Pamela_Armature loaded: {len(pam_bones)} bones (81 canonical + 10 twin-pigtail)")
    assert len(pam_bones) == 91, f"Expected 91 bones on C11_Pamela_Armature, got {len(pam_bones)}"

    # Hide LOD1/LOD2 + slingshot copies from showcase viewport clutter
    for lod_name in (
        "C11_Pamela_LOD1", "C11_Pamela_LOD2",
        "SM_WaistRope_C11_Pamela_LOD1", "SM_WaistRope_C11_Pamela_LOD2",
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

    col_props = get_or_create_collection("COL_Props_Pamela")
    props_dict = build_all_pamela_props(col_props)
    setup_studio_stage_and_lighting()

    # 3. Bake & audit all 9 Pamela Hero Clips + 1 Shared Target Clip onto C11_Pamela_Armature (91 bones!)
    print("\n--- Baking & Auditing 9 C11_Pamela Hero Clips + 1 Shared Target Clip (91 bones) ---")
    qa_reports = []
    for name, n_frames, fn, is_loop, grounded in PAMELA_CLIPS + TARGET_CLIPS:
        bake_canonical_action(pam_arm, pam_mesh, name, n_frames, fn, pam_bones)
        qa_reports.append(audit_action(pam_arm, pam_mesh, name, n_frames, is_loop, grounded, pam_bones, fn))

    # 4. Render 2x3 sunlit EEVEE QA contact sheet
    qa_png = None
    if render_qa:
        qa_png = render_qa_contact_sheet(pam_arm, pam_mesh, props_dict, out_png=out_qa_png)

    # 5. Leave saved showcase blend cleanly posed at Holens_HoldLoop frame 12 (poised marble strategist!)
    pam_arm.animation_data.action = bpy.data.actions["AN_C11_Pamela_Holens_HoldLoop"]
    bpy.context.scene.frame_start = 1
    bpy.context.scene.frame_end = 48
    bpy.context.scene.frame_set(12)
    bpy.context.view_layer.update()

    for p_obj in props_dict.values():
        set_hierarchy_visible(p_obj, False)
    place_holens_in_palm(props_dict["holens_palm"], pam_arm)
    set_hierarchy_visible(props_dict["holens_palm"], True)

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
    """Open already-baked C11_Pamela_AllSkills_Animations.blend and render only the 2x3 sunlit EEVEE QA sheet."""
    bpy.ops.wm.open_mainfile(filepath=blend_path)
    pam_arm  = bpy.data.objects["C11_Pamela_Armature"]
    pam_mesh = bpy.data.objects["C11_Pamela_LOD0"]
    props_dict = {
        "holens_palm":  bpy.data.objects["PROP_Holens_Palm_Root"],
        "holens_fan":   bpy.data.objects["SM_Prop_Holens_FanScatter"],
        "chalk_line":   bpy.data.objects["SM_Prop_Patintero_ChalkLine"],
        "swan_boat":    bpy.data.objects["PROP_SwanBoat_Root"],
        "boat_wake":    bpy.data.objects["SM_Prop_Boat_Wake"],
        "slip_marbles": bpy.data.objects["SM_Prop_Holens_SlipCluster"],
    }
    return render_qa_contact_sheet(pam_arm, pam_mesh, props_dict, out_png=out_qa_png)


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
