"""
Hero #7: C10_Tere (Controller — Dr. Kwak-Kwak Knot / Goma Pitikan Sleep / Trumpo Spinning Top) — Complete 12-Clip Game-Ready Animation Suite
Blender 5.3.0 | 30 fps | Canonical 81-Bone + 21-Bone Long-Hair Drape + Skirt/Cape/Pouch-Safe Auto-IK Engine | ZERO .scale fcurves

Clips baked onto C10_Tere_Armature (102 bones: 81 canonical + hair_root + 20 long-hair bones hair_r/cr/c/cl/l_01..04 + pouch_swing,
0.990 m tall, saved in C10_Tere_AllSkills_Animations.blend):

  Skill 1 — Dr. Kwak-Kwak Knot (Tie-Dye Woven Knot Orb):
    1. AN_C10_Tere_Kwak_Equip              (1..22) : Twirls both wrists playfully wrapping & cinching tie-dye knot orb, settles into bouncy tossing poise
    2. AN_C10_Tere_Kwak_HoldLoop           (1..48) : SEAMLESS LOOP — Playful groovy sway holding tie-dye knot orb aloft in right palm, left hand swirling lightly
    3. AN_C10_Tere_Kwak_TossCast           (1..28) : Springy underhand-to-side lob releasing knot orb on smooth arc w/ twirling wrist flourish & bounce back

  Skill 2 — Goma Pitikan Sleep (Filipino Rubber-Band Finger-Gun):
    4. AN_C10_Tere_Goma_Equip              (1..22) : Hooks colorful goma rubber band onto extended left thumb & index finger, pinches back loop w/ right fingers
    5. AN_C10_Tere_Goma_HoldLoop           (1..48) : SEAMLESS LOOP — Classic Filipino Goma Pitikan finger-gun aim! Crisp L-shape left hand, right hand pulled taut near cheek
    6. AN_C10_Tere_Goma_FlickCast          (1..26) : Crisp elastic rubber-band snap release! Right fingers pop open back, left kicks up from twang recoil, playful wink/nod

  Skill 3 — Trumpo Spinning Top (Authentic Filipino Whip-Throw + String Snap-Back):
    7. AN_C10_Tere_Trumpo_Equip            (1..24) : Winds last tight spiral of tyate string around wooden Trumpo w/ nimble circling hands, slips tansan cap between fingers
    8. AN_C10_Tere_Trumpo_HoldLoop         (1..48) : SEAMLESS LOOP — Authentic Filipino Trumpo champion cocked stance! Right arm cocked high behind right ear, bouncy shift
    9. AN_C10_Tere_Trumpo_SpinCast         (1..32) : Iconic Filipino Trumpo whip-throw + string SNAP-BACK! Steps forward, whips diagonally down-forward, JERKS hand sharply back!

  3 Shared Target Clips (ALL 3 SEAMLESS LOOPS, proportion-adaptive across ALL 12 canonical Youngstars, skirt/cape/hair/pouch safe!):
   10. AN_C10_Tere_Target_Kwak_Tethered    (1..32) : SEAMLESS LOOP — Caught in Dr. Kwak-Kwak's human knot! Arms awkwardly crossed/bound inward near torso, straining sideways/back
   11. AN_C10_Tere_Target_Goma_Sleep       (1..40) : SEAMLESS LOOP — Lulled to sleep standing up! Slouched knees, limp dangling arms, head drooping heavily onto chest swaying softly
   12. AN_C10_Tere_Target_Trumpo_Dizzy     (1..36) : SEAMLESS LOOP — Spinning-top vertigo! Wide unsteady figure-8 sway, right hand clutching temple, left arm waving for balance

Exporter & Reusable Engine API:
  Exposes `get_tere_action_evaluators()`, `get_shared_target_evaluators()`,
  `eval_target_kwak_tethered`, `eval_target_goma_sleep`, `eval_target_trumpo_dizzy`,
  `bake_canonical_action`, `pose_tere_hair`, `solve_limb_ik` (`solve_2bone_ik_auto`),
  `aim_bone_world` (`aim_bone_world_y`), `ground_feet_flat`, `zero_scale_fcurves` (`strip_scale_fcurves`),
  `apply_kid_pose`, `TERE_CLIPS`, and `TARGET_CLIPS`.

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
TERE_BLEND   = os.path.join(CHARS_ROOT, "C10_Tere",   "C10_Tere.blend")
MANOY_BLEND  = os.path.join(CHARS_ROOT, "C09_Manoy",  "C09_Manoy.blend")
PAENG_BLEND  = os.path.join(CHARS_ROOT, "C06_Paeng",  "C06_Paeng.blend")
ORIANG_BLEND = os.path.join(CHARS_ROOT, "C05_Oriang", "C05_Oriang.blend")
JOPAY_BLEND  = os.path.join(CHARS_ROOT, "C04_Jopay",  "C04_Jopay.blend")
KIKAY_BLEND  = os.path.join(CHARS_ROOT, "C07_Kikay",  "C07_Kikay.blend")
INGGO_BLEND  = os.path.join(CHARS_ROOT, "C03_Inggo",  "C03_Inggo.blend")

OUT_BLEND    = os.path.join(CHARS_ROOT, "C10_Tere",   "C10_Tere_AllSkills_Animations.blend")
QA_LOCAL_PNG = os.path.join(CHARS_ROOT, "C10_Tere",   "tere_animations_qa.png")
QA_BRAIN_PNG = "/Users/virgiliosalcedo/.gemini/antigravity/brain/1c81d245-8a3b-4b48-b73e-57ee6e51b159/tere_animations_qa.png"

WITNESS_STAGE_X_1 = 2.40   # Witness 1 (C09_Manoy — Target Kwak Tethered)
WITNESS_STAGE_X_2 = 4.60   # Witness 2 (C05_Oriang — Target Goma Sleep)
WITNESS_STAGE_X_3 = 6.80   # Witness 3 (C06_Paeng — Target Trumpo Dizzy)

# Reference rig proportions (C03_Inggo) for proportion-adaptive shared target clips across all 12 kids
REF_PEL_Z     = 0.4666
REF_SH_Z      = 0.6735
REF_FT_Z      = 0.0566
REF_USABLE_LG = REF_PEL_Z - REF_FT_Z   # 0.4100 m
REF_ARM_LEN   = 0.2463

# Calibrated Tere prop dimensions (1 Blender unit = 1 metre)
KWAK_ORB_RAD     = 52.0 * MM   # 104 mm diameter vibrant woven tie-dye knot orb
GOMA_BAND_RAD    =  3.4 * MM   # crisp readable stretched rubber band tube radius
TRUMPO_DIA       = 78.0 * MM   # 78 mm diameter authentic wooden Trumpo top
TRUMPO_HGT       = 94.0 * MM   # 94 mm total height incl. steel pako tip
TRUMPO_NAIL_LEN  = 16.0 * MM   # gleaming steel pako tip touching asphalt Z=0.000m
TANSAN_RAD       = 15.5 * MM   # flattened Filipino soda bottle cap (tansan) ring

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

# C10_Tere's 5 long-hair chains (each 4 segments: _01.._04)
TERE_HAIR_CHAINS = [
    ("hair_r",  -1.00, 0.20),   # outer right shoulder lock
    ("hair_cr", -0.48, 0.12),   # center-right back lock
    ("hair_c",   0.00, 0.08),   # center spine lock
    ("hair_cl",  0.48, 0.12),   # center-left back lock
    ("hair_l",   1.00, 0.20),   # outer left shoulder lock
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
# Reused directly from build_manoy_animations.py + C10_Tere Long-Hair Drape!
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
# Expressive Filipino Street-Game Finger Posing (Kwak / Goma Pitikan / Trumpo / Targets)
# ---------------------------------------------------------------------------
def pose_fingers(arm, side, curl=0.40, spread=0.28, grip_style='default'):
    sign = -1.0 if side == 'l' else 1.0
    if grip_style == 'kwak_cradle':
        # Cupped groovy palm balancing Dr. Kwak-Kwak's tie-dye knot orb aloft!
        per_finger = [0.22, 0.26, 0.30, 0.26]
        splay_mult = 0.56
    elif grip_style == 'kwak_swirl':
        # Playful hypnotic swirling street-magician fingers (curved pinky/index flair)!
        per_finger = [0.06, 0.24, 0.36, 0.14]
        splay_mult = 0.72
    elif grip_style == 'kwak_cinch':
        # Nimble weaving fingers cinching the tie-dye cord knot!
        per_finger = [0.52, 0.58, 0.70, 0.64]
        splay_mult = 0.34
    elif grip_style == 'goma_gun':
        # ICONIC Filipino Goma Pitikan L-SHAPE FINGER-GUN! Straight forward index + upright thumb + curled 3 fingers!
        per_finger = [-0.08, 1.02, 1.06, 1.02]
        splay_mult = 0.06
    elif grip_style == 'goma_pinch':
        # Crisp thumb-and-index elastic tension pinch drawing the back rubber band loop!
        per_finger = [0.64, 0.32, 0.44, 0.36]
        splay_mult = 0.42
    elif grip_style == 'goma_release':
        # Snappy popped-open release fingers right after flicking the rubber band!
        per_finger = [-0.04, 0.06, 0.12, 0.08]
        splay_mult = 0.94
    elif grip_style == 'trumpo_grip':
        # Authentic Filipino Trumpo champion grip holding wound wooden top + tansan cap between index & middle!
        per_finger = [0.68, 0.74, 0.86, 0.84]
        splay_mult = 0.20
    elif grip_style == 'trumpo_snap':
        # Firm snappy fist holding the flattened tansan cap ring during explosive string pullback!
        per_finger = [0.88, 0.94, 0.96, 0.92]
        splay_mult = 0.10
    elif grip_style == 'tether_strain':
        # Tense straining hands bound at the wrists trying to yank free from Dr. Kwak-Kwak's knot!
        per_finger = [0.76, 0.82, 0.84, 0.78]
        splay_mult = 0.24
    elif grip_style == 'sleep_limp':
        # Completely relaxed slack drooping fingers dangling peacefully while asleep!
        per_finger = [0.22, 0.26, 0.30, 0.32]
        splay_mult = 0.18
    elif grip_style == 'dizzy_temple':
        # Soft open cupped palm clutching woozy forehead/temple during Trumpo vertigo!
        per_finger = [0.18, 0.22, 0.26, 0.24]
        splay_mult = 0.34
    elif grip_style == 'open':
        per_finger = [0.04, 0.06, 0.08, 0.10]
        splay_mult = 0.92
    elif grip_style == 'grace':
        per_finger = [0.10, 0.18, 0.24, 0.14]
        splay_mult = 0.64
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

    if grip_style == 'goma_gun':
        # Thumb raised straight UP forming crisp unmistakable 90-deg L-shape with extended index!
        thumb_spec = [("01", -sign * 22.0, -sign * 28.0), ("02", -sign * 8.0, 0.0), ("03", -sign * 4.0, 0.0)]
    elif grip_style == 'goma_pinch':
        # Thumb pressed cleanly against index tip pinching the stretched rubber band!
        thumb_spec = [("01", sign * 34.0, -sign * 14.0), ("02", sign * 38.0, 0.0), ("03", sign * 24.0, 0.0)]
    elif grip_style == 'goma_release':
        thumb_spec = [("01", -sign * 12.0, -sign * 24.0), ("02", -sign * 4.0, 0.0), ("03", 0.0, 0.0)]
    elif grip_style in ('trumpo_grip', 'trumpo_snap', 'tether_strain'):
        thumb_spec = [("01", sign * 40.0, -sign * 24.0), ("02", sign * 36.0, 0.0), ("03", sign * 26.0, 0.0)]
    elif grip_style in ('kwak_cradle', 'kwak_swirl', 'dizzy_temple'):
        thumb_spec = [("01", sign * 12.0, -sign * 20.0), ("02", sign * 10.0, 0.0), ("03", sign * 6.0, 0.0)]
    elif grip_style == 'sleep_limp':
        thumb_spec = [("01", sign * 12.0, -sign * 8.0), ("02", sign * 10.0, 0.0), ("03", sign * 8.0, 0.0)]
    elif grip_style == 'open':
        thumb_spec = [("01", sign * 4.0, -sign * 22.0), ("02", sign * 4.0, 0.0), ("03", sign * 2.0, 0.0)]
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
# CRITICAL LONG-HAIR DRAPE ENGINE FOR C10_TERE (hair_root + 5x4 chains)
# Guarantees flowing behind-the-shoulders secondary motion & ZERO neck/shoulder/chest clipping!
# ---------------------------------------------------------------------------
def pose_tere_hair(
    arm,
    head_pitch=0.0,
    head_yaw=0.0,
    sway_x=0.0,
    sway_y=0.0,
    head_roll=0.0,
    spine_pitch=0.0,
    pelvis_pitch=0.0,
    wave_phase=0.0,
    wave_amp=0.0,
):
    """
    Flowing, torso- & shoulder-collision-safe long-hair drape solver for C10_Tere's 21 hair bones
    (`hair_root` + 5 four-segment chains: `hair_r`, `hair_cr`, `hair_c`, `hair_cl`, `hair_l`).
    No-ops cleanly on rigs without `hair_root` so shared target clips run identically across all 12 kids!

    Args:
      arm        : C10_Tere_Armature (or any Youngstar armature)
      head_pitch : Head pitch in degrees (neg = chin down, pos = chin up)
      head_yaw   : Head yaw in degrees (pos = looking left +X, neg = looking right -X)
      sway_x     : Lateral inertial whip/sway (-1..+1, +sway pushes hair toward torso left +X)
      sway_y     : Fore/aft inertial whip/lift (0..+1 lifts hair backward behind shoulders!)
    """
    pb_root = arm.pose.bones.get("hair_root")
    if pb_root is None:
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

    # 1. Counter-rotate `hair_root` (pure zero-weight pivot!) smoothly so head turns/tilts never drag back hair into neck/chest!
    root_yaw_c   = clamp(-head_yaw * 0.74, -32.0, 32.0)
    root_roll_c  = clamp(-head_roll * 0.48, -14.0, 14.0)
    fwd_bow = max(0.0, -(pelvis_pitch + spine_pitch))
    look_up = max(0.0, head_pitch)
    look_dn = max(0.0, -head_pitch)
    # Positive rotation around +torso_left swings downward (-Z) hair toward +torso_back (+Y)!
    # Keep >= +4 deg back lift on head droop so collar stays clear without stiff hover!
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

    # 2. Build live torso/neck/shoulder/upperarm collision spheres in world space!
    #    Guarantees ZERO hair clipping into neck, shoulders, raised arms, or tie-dye tank!
    colliders = []
    for bname, rad, back_off in (
        ("neck_01",  0.070,  0.008),
        ("spine_05", 0.090,  0.012),
        ("spine_04", 0.092,  0.012),
        ("spine_03", 0.088,  0.008),
        ("spine_02", 0.082,  0.006),
        ("spine_01", 0.078,  0.004),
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

    # 3. Pose each of the 5 four-segment hair chains sequentially (01 -> 02 -> 03 -> 04)
    #    Strong shoulder/neck clearance on 01..02; soft gravity-weighted silky S-curve drape on 03..04!
    seg_specs = (
        # (seg, sway_w, back_decay, grav_w, min_back_scale, max_seg_deg)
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

            # Shortest-arc smooth clamped rotation from nat_dir -> want_dir (zero kinks, zero roll artifacts!)
            q_delta = nat_dir.rotation_difference(want_dir)
            ang = q_delta.angle
            max_rad = deg(max_seg_deg)
            if ang > max_rad and ang > 1e-5:
                q_delta = Quaternion(q_delta.axis, max_rad)

            apply_bone_world_delta_rot(arm, pb, q_delta)
            bpy.context.view_layer.update()


# ---------------------------------------------------------------------------
# Secondary Motion for Waist Pouch + 2-seg/3-seg/4-seg Skirt + Cape (12-Kid Safe!)
# ---------------------------------------------------------------------------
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
    plus leg-clearance-safe layered skirt drape on ALL skirted girls
    (C07_Kikay 2-seg pleated mini skirt, C05_Oriang 3-seg tiered skirt, C01_Narda)
    and optional hip bag / back cape safety.
    """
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

        root_lift_deg = 0.0 if has_03 else clamp((max_fwd_thigh - 10.0) * 0.48 * (1.0 - seated_w), 0.0, 21.0)
        asym_fwd = thigh_fwd_ang['l'] - thigh_fwd_ang['r']
        root_roll_help = 0.0 if has_03 else clamp(asym_fwd * 0.12, -5.5, 5.5)

        if pelvis_pitch > 0.0 and seated_w > 0.05:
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
                if cname in ("f", "fl", "fr"):
                    direct_front_clear = seated_w * (96.0 if has_04 else 82.0)
                elif cname in ("l", "r"):
                    direct_front_clear = seated_w * (96.0 if has_04 else 72.0)
                else:
                    direct_front_clear = seated_w * (102.0 if has_04 else 72.0)

            front_bias = crouch_front_extra if cname in ("f", "fl", "fr") else (crouch_front_extra * 0.42)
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
                    ("01", flare_tot * 0.72, skirt_swish_yaw * 0.25, wind_mag * 0.30),
                    ("02", flare_tot * 0.18 + hem_ripple * 0.40, skirt_swish_yaw * 0.40, wind_mag * 0.40),
                    ("03", flare_tot * 0.10 + hem_ripple * 0.60, skirt_swish_yaw * 0.35, wind_mag * 0.30),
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
    foot_l_xy=( 0.118, -0.052), foot_r_xy=(-0.118,  0.048),
    foot_l_z=0.0, foot_r_z=0.0,
    foot_l_pitch=0.0, foot_r_pitch=0.0,
    foot_l_yaw=0.0, foot_r_yaw=0.0,
    ball_l_flat=False, ball_r_flat=False,
    knee_l_bias=Vector(( 0.15, -0.38, -0.08)),
    knee_r_bias=Vector((-0.15, -0.38, -0.08)),
    hand_l_tgt=Vector(( 0.21, -0.12, 0.56)),
    hand_r_tgt=Vector((-0.21, -0.12, 0.56)),
    hand_l_head_off=None,
    hand_r_head_off=None,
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
    hair_sway_x=0.0, hair_sway_y=0.0,
    hair_wave_phase=0.0, hair_wave_amp=0.0,
    proportional=False,
):
    """
    Rest-origin-normalized, rest-roll-agnostic pose applier for ALL 12 KALYEAH Youngstars!
    Automatically drives `pose_tere_hair` on C10_Tere (21 hair bones) and `pose_pouch_and_skirt`
    on all canonical pouches, skirts, and hip bags!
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

    # Arms & Hands (with optional head-relative temple/forehead target for universal dizzy hand tracking!)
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

    # Secondary waist pouch + skirt drape + C10_Tere's 21-bone long-hair drape (active automatically where bones exist!)
    bpy.context.view_layer.update()
    pose_pouch_and_skirt(
        arm,
        pelvis_pitch=pelvis_pitch, pelvis_roll=pelvis_roll, pelvis_yaw=pelvis_yaw,
        pouch_out_deg=pouch_out_deg, pouch_back_deg=pouch_back_deg,
        skirt_billow=skirt_billow, skirt_swish_yaw=skirt_swish_yaw,
        skirt_wave_phase=skirt_wave_phase, skirt_wave_amp=skirt_wave_amp,
        skirt_wind_xy=skirt_wind_xy,
    )
    pose_tere_hair(
        arm,
        head_pitch=head_pitch,
        head_yaw=head_yaw,
        sway_x=hair_sway_x,
        sway_y=hair_sway_y,
        head_roll=head_roll,
        spine_pitch=spine_pitch,
        pelvis_pitch=pelvis_pitch,
        wave_phase=hair_wave_phase,
        wave_amp=hair_wave_amp,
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
# C10_Tere measured proportions: pelZ=0.5087, footZ=0.0683, shZ=0.7164, armL=0.2668, legL=0.4001
# ---------------------------------------------------------------------------
def eval_tere_ready(u=0.0):
    """Groovy, bouncy, mischievous Filipino street-game weaver & Trumpo champion ready stance."""
    w = u * 2.0 * math.pi
    b = math.sin(w)
    return dict(
        pelvis_dx=0.004, pelvis_dy=0.0, pelvis_dz=-0.030 + 0.008 * b,
        pelvis_pitch=-4.0, pelvis_roll=2.0, pelvis_yaw=-8.0,
        spine_pitch=-4.0, spine_roll=-2.0, spine_yaw=8.0,
        head_pitch=6.0, head_roll=-4.0, head_yaw=2.0,
        clav_lift_l=4.0, clav_lift_r=5.0,
        clav_fwd_l=4.0, clav_fwd_r=5.0,
        foot_l_xy=( 0.126, -0.056), foot_r_xy=(-0.124,  0.052),
        foot_l_z=0.0, foot_r_z=0.0,
        foot_l_pitch=0.0, foot_r_pitch=0.0,
        foot_l_yaw=12.0, foot_r_yaw=-14.0,
        ball_l_flat=False, ball_r_flat=False,
        knee_l_bias=Vector(( 0.16, -0.38, -0.08)),
        knee_r_bias=Vector((-0.16, -0.38, -0.08)),
        hand_l_tgt=Vector(( 0.205, -0.115, 0.555 + 0.008 * b)),
        hand_r_tgt=Vector((-0.205, -0.120, 0.555 + 0.008 * b)),
        elbow_l_off=Vector(( 0.24,  0.18, -0.12)),
        elbow_r_off=Vector((-0.24,  0.18, -0.12)),
        hand_aim_l=Vector(( 0.14, -0.72, -0.68)),
        hand_aim_r=Vector((-0.14, -0.72, -0.68)),
        palm_l=Vector((-0.88, -0.24, -0.22)),
        palm_r=Vector(( 0.88, -0.24, -0.22)),
        hand_curl_l=0.34, hand_curl_r=0.34,
        hand_spread_l=0.34, hand_spread_r=0.34,
        grip_l='default', grip_r='default',
        pouch_out_deg=5.0, pouch_back_deg=1.0,
        hair_sway_x=0.04 * math.cos(w), hair_sway_y=0.06,
        hair_wave_phase=w, hair_wave_amp=0.10,
    )


# ===========================================================================
# SKILL 1 — DR. KWAK-KWAK KNOT (Equip 22f, HoldLoop 48f, TossCast 28f)
# Groovy, mischievous tie-dye knot weaving, playful orb swirl & flourish toss!
# ===========================================================================
def eval_kwak_hold_loop(u):
    """
    2. AN_C10_Tere_Kwak_HoldLoop (1..48, SEAMLESS LOOP f1 == f48!):
    Playful groovy sway holding the vibrant tie-dye knot orb aloft in her cupped right palm,
    while her left hand swirls lightly in a hypnotic figure-8 in front like casting a cheeky street trick!
    (QA PANEL 1 at f12 -> u = 11/47 ~ 0.2340!)
    """
    w  = u * 2.0 * math.pi
    s1 = math.sin(w)
    c1 = math.cos(w)
    s2 = math.sin(2.0 * w)
    c2 = math.cos(2.0 * w)
    groove = 0.5 - 0.5 * c2            # upbeat double-time street rhythm bounce!

    return dict(
        pelvis_dx=-0.016 + 0.022 * s1,
        pelvis_dy=-0.006 + 0.006 * c1,
        pelvis_dz=-0.056 + 0.018 * c2,
        pelvis_pitch=-6.0 - 2.0 * groove,
        pelvis_roll=5.0 * s1 + 2.0,
        pelvis_yaw=-14.0 + 7.0 * s1,
        spine_pitch=-4.0 + 2.5 * groove,
        spine_roll=-6.5 * s1 - 2.5,
        spine_yaw=12.0 - 5.5 * s1,
        head_pitch=7.0 + 3.0 * c2,
        head_roll=-10.0 - 4.5 * s1,    # cheeky groovy tilt smiling straight downrange!
        head_yaw=6.0 + 4.0 * c1,
        clav_lift_l=8.0 + 3.0 * groove,
        clav_lift_r=14.0 + 4.0 * groove,
        clav_fwd_l=14.0 + 3.0 * c1,
        clav_fwd_r=10.0 - 3.0 * s1,
        foot_l_xy=( 0.132, -0.072),
        foot_r_xy=(-0.134,  0.064),
        foot_l_z=0.0, foot_r_z=0.0,
        foot_l_pitch=0.0, foot_r_pitch=0.0,
        foot_l_yaw=14.0, foot_r_yaw=-18.0,
        ball_l_flat=False, ball_r_flat=False,
        knee_l_bias=Vector(( 0.17, -0.39, -0.06)),
        knee_r_bias=Vector((-0.17, -0.39, -0.06)),
        # Right hand held PROUDLY ALOFT & CLEAR OUT-RIGHT cradling the vibrant tie-dye knot orb on open palm UP!
        hand_r_tgt=Vector((-0.236 + 0.016 * s1, -0.186 - 0.014 * c1, 0.712 + 0.022 * c2)),
        elbow_r_off=Vector((-0.26,  0.12, -0.22)),
        hand_aim_r=Vector((-0.18, -0.96,  0.18)),
        palm_r=Vector(( 0.04, -0.08,  0.99)),              # crisp palm UP proudly presenting tie-dye orb!
        hand_curl_r=0.20, hand_spread_r=0.58, grip_r='kwak_cradle',
        # Left hand swirling playfully out-front-left (leaving rainbow tie-dye spiral shirt 100% unobstructed!)
        hand_l_tgt=Vector(( 0.172 + 0.048 * c1, -0.248 - 0.026 * s2, 0.625 + 0.036 * s1)),
        elbow_l_off=Vector(( 0.28,  0.12, -0.14)),
        hand_aim_l=Vector((-0.28 + 0.22 * c1, -0.88,  0.24 + 0.16 * s1)),
        palm_l=Vector((-0.56, -0.34, -0.75)),
        hand_curl_l=0.18, hand_spread_l=0.72, grip_l='kwak_swirl',
        blink_l=0.0, blink_r=0.0,
        pouch_out_deg=8.0 + 3.0 * groove, pouch_back_deg=2.5 * c2,
        # Lagged groovy hair sway cleanly behind her shoulders!
        hair_sway_x=-0.26 * c1,
        hair_sway_y=0.14 + 0.08 * groove,
        hair_wave_phase=w,
        hair_wave_amp=0.22,
    )


def eval_kwak_equip(u):
    """
    1. AN_C10_Tere_Kwak_Equip (1..22, non-loop):
      f1..f14  : Twirls both wrists playfully wrapping & cinching her tie-dye knot orb in front of chest!
      f15..f22 : Crisp cinch-pop raising orb aloft onto right palm, settling into bouncy Kwak_HoldLoop poise!
    """
    ready = eval_tere_ready(0.0)
    hold0 = eval_kwak_hold_loop(0.0)

    def make_weave(s):
        # 2 full playful circling wrist twirls around the knot orb!
        ang = s * 4.0 * math.pi
        sa, ca = math.sin(ang), math.cos(ang)
        r_orb = 0.048
        return dict(
            pelvis_dx=0.008 * sa, pelvis_dy=-0.004, pelvis_dz=-0.054 + 0.012 * ca,
            pelvis_pitch=-8.0, pelvis_roll=3.0 * sa, pelvis_yaw=-8.0 + 5.0 * ca,
            spine_pitch=-7.0, spine_roll=-4.0 * sa, spine_yaw=8.0 - 4.0 * ca,
            head_pitch=-8.0 + 4.0 * ca, head_roll=-8.0 - 4.0 * sa, head_yaw=4.0,
            clav_lift_l=10.0, clav_lift_r=10.0, clav_fwd_l=18.0, clav_fwd_r=18.0,
            foot_l_xy=( 0.130, -0.068), foot_r_xy=(-0.130,  0.060),
            foot_l_z=0.0, foot_r_z=0.0,
            foot_l_pitch=0.0, foot_r_pitch=0.0,
            foot_l_yaw=13.0, foot_r_yaw=-16.0,
            ball_l_flat=False, ball_r_flat=False,
            knee_l_bias=Vector(( 0.17, -0.39, -0.06)),
            knee_r_bias=Vector((-0.17, -0.39, -0.06)),
            # Hands orbiting each other cinching the knot orb cleanly in front of chest (zero collision!)
            hand_l_tgt=Vector(( 0.068 + r_orb * 0.55 * ca, -0.242 - 0.024 * sa, 0.625 + r_orb * sa)),
            elbow_l_off=Vector(( 0.26,  0.10, -0.12)),
            hand_aim_l=Vector((-0.42, -0.84,  0.22 + 0.25 * ca)),
            palm_l=Vector((-0.78, -0.24,  0.54 * ca)),
            hand_curl_l=0.52, hand_spread_l=0.34, grip_l='kwak_cinch',
            hand_r_tgt=Vector((-0.068 - r_orb * 0.55 * ca, -0.248 + 0.024 * sa, 0.625 - r_orb * sa)),
            elbow_r_off=Vector((-0.26,  0.10, -0.12)),
            hand_aim_r=Vector(( 0.42, -0.84,  0.22 - 0.25 * ca)),
            palm_r=Vector(( 0.78, -0.24, -0.54 * ca)),
            hand_curl_r=0.52, hand_spread_r=0.34, grip_r='kwak_cinch',
            pouch_out_deg=8.0, pouch_back_deg=2.0,
            hair_sway_x=-0.18 * sa, hair_sway_y=0.12,
            hair_wave_phase=ang, hair_wave_amp=0.18,
        )

    cinch_pop = dict(hold0)
    cinch_pop["pelvis_dz"] = -0.036
    cinch_pop["hand_r_tgt"] = Vector((-0.245, -0.195, 0.760))
    cinch_pop["hand_l_tgt"] = Vector(( 0.200, -0.225, 0.635))
    cinch_pop["hair_sway_y"] = 0.26

    if u < 0.18:
        return blend_pose_dicts(ready, make_weave(0.0), smoothstep(u / 0.18))
    elif u < 0.64:
        return make_weave((u - 0.18) / 0.46)
    elif u < 0.80:
        return blend_pose_dicts(make_weave(1.0), cinch_pop, ease_out_cubic((u - 0.64) / 0.16))
    else:
        return blend_pose_dicts(cinch_pop, hold0, smoothstep((u - 0.80) / 0.20))


def eval_kwak_toss_cast(u):
    """
    3. AN_C10_Tere_Kwak_TossCast (1..28, non-loop):
      f1..f12  : Springy underhand-to-side lob wind-up & smooth forward-up arc release of knot orb!
      f13..f20 : Playful twirling wrist flourish high-forward following the arc!
      f21..f28 : Upbeat springy bounce back to grounded ready stance!
    """
    hold0 = eval_kwak_hold_loop(0.0)
    ready = eval_tere_ready(0.0)

    # f6 (u~0.20): Springy low-side underhand lob anticipation!
    lob_wind = dict(
        pelvis_dx=-0.022, pelvis_dy=0.014, pelvis_dz=-0.118,
        pelvis_pitch=-14.0, pelvis_roll=5.0, pelvis_yaw=-26.0,
        spine_pitch=-11.0, spine_roll=-4.0, spine_yaw=-18.0,
        head_pitch=16.0, head_roll=-6.0, head_yaw=36.0,
        clav_lift_l=10.0, clav_lift_r=2.0, clav_fwd_l=16.0, clav_fwd_r=-12.0,
        foot_l_xy=( 0.132, -0.078), foot_r_xy=(-0.136,  0.088),
        foot_l_z=0.0, foot_r_z=0.0,
        foot_l_pitch=0.0, foot_r_pitch=0.0,
        foot_l_yaw=12.0, foot_r_yaw=-22.0,
        ball_l_flat=False, ball_r_flat=False,
        knee_l_bias=Vector(( 0.17, -0.40, -0.05)),
        knee_r_bias=Vector((-0.18, -0.36, -0.06)),
        hand_l_tgt=Vector(( 0.165, -0.255, 0.605)),
        elbow_l_off=Vector(( 0.26,  0.08, -0.12)),
        hand_aim_l=Vector((-0.16, -0.92,  0.34)),
        palm_l=Vector((-0.82, -0.22, -0.52)),
        hand_curl_l=0.22, hand_spread_l=0.62, grip_l='kwak_swirl',
        hand_r_tgt=Vector((-0.258,  0.042, 0.458)),       # cupped right hand dipped back-side for springy underhand lob!
        elbow_r_off=Vector((-0.28,  0.22, -0.08)),
        hand_aim_r=Vector((-0.36, -0.78, -0.50)),
        palm_r=Vector(( 0.26, -0.62,  0.74)),
        hand_curl_r=0.28, hand_spread_r=0.52, grip_r='kwak_cradle',
        pouch_out_deg=11.0, pouch_back_deg=-5.0,
        hair_sway_x=0.35, hair_sway_y=0.22,
        hair_wave_phase=0.8, hair_wave_amp=0.24,
    )

    # f12 (u~0.42): Smooth underhand-to-side lob release peak!
    lob_release = dict(
        pelvis_dx=0.018, pelvis_dy=-0.044, pelvis_dz=-0.036,
        pelvis_pitch=-6.0, pelvis_roll=-4.0, pelvis_yaw=16.0,
        spine_pitch=4.0, spine_roll=5.0, spine_yaw=16.0,
        head_pitch=14.0, head_roll=-10.0, head_yaw=-24.0,
        clav_lift_l=12.0, clav_lift_r=18.0, clav_fwd_l=-8.0, clav_fwd_r=26.0,
        foot_l_xy=( 0.132, -0.118), foot_r_xy=(-0.136,  0.104),
        foot_l_z=0.0, foot_r_z=0.025,
        foot_l_pitch=0.0, foot_r_pitch=-16.0,
        foot_l_yaw=10.0, foot_r_yaw=-14.0,
        ball_l_flat=False, ball_r_flat=True,
        knee_l_bias=Vector(( 0.16, -0.42, -0.06)),
        knee_r_bias=Vector((-0.17, -0.36, -0.08)),
        hand_l_tgt=Vector(( 0.268,  0.005, 0.590)),
        elbow_l_off=Vector(( 0.28,  0.18, -0.12)),
        hand_aim_l=Vector(( 0.72,  0.32, -0.62)),
        palm_l=Vector((-0.44, -0.64, -0.62)),
        hand_curl_l=0.14, hand_spread_l=0.72, grip_l='grace',
        hand_r_tgt=Vector((-0.078, -0.345, 0.768)),       # sweeping smoothly up-forward releasing orb!
        elbow_r_off=Vector((-0.24, -0.02, -0.12)),
        hand_aim_r=Vector(( 0.12, -0.84,  0.52)),
        palm_r=Vector(( 0.20, -0.44,  0.88)),
        hand_curl_r=0.08, hand_spread_r=0.80, grip_r='open',
        pouch_out_deg=11.0, pouch_back_deg=-7.0,
        hair_sway_x=-0.42, hair_sway_y=0.45,
        hair_wave_phase=2.4, hair_wave_amp=0.30,
    )

    # f16..f20: Playful twirling wrist flourish!
    flourish_peak = dict(lob_release)
    flourish_peak["pelvis_dz"] = -0.048
    flourish_peak["spine_pitch"] = 8.0
    flourish_peak["head_roll"] = -14.0
    flourish_peak["hand_r_tgt"] = Vector(( 0.025, -0.285, 0.818))
    flourish_peak["elbow_r_off"] = Vector((-0.22, -0.04, -0.06))
    flourish_peak["hand_aim_r"] = Vector(( 0.36, -0.62,  0.70))
    flourish_peak["palm_r"]     = Vector(( 0.78, -0.38, -0.48))
    flourish_peak["grip_r"]     = 'kwak_swirl'
    flourish_peak["hair_sway_x"] = -0.22
    flourish_peak["hair_sway_y"] = 0.28

    if u < 0.22:
        return blend_pose_dicts(hold0, lob_wind, smoothstep(u / 0.22))
    elif u < 0.44:
        s = (u - 0.22) / 0.22
        se = ease_out_cubic(s)
        res = blend_pose_dicts(lob_wind, lob_release, se)
        # Smooth upward lob sweep arc (dips cleanly mid-swing!)
        res["hand_r_tgt"].z -= 0.065 * math.sin(s * math.pi)
        res["grip_r"] = 'open' if s > 0.62 else 'kwak_cradle'
        res["foot_r_z"] = max(res["foot_r_z"], 0.090 * math.sin(deg(max(0.0, -res["foot_r_pitch"]))))
        res["ball_r_flat"] = res["foot_r_pitch"] < -2.0
        return res
    elif u < 0.72:
        s = (u - 0.44) / 0.28
        ang = s * 2.0 * math.pi
        res = blend_pose_dicts(lob_release, flourish_peak, smoothstep(min(1.0, s * 1.4)))
        # Crisp stylized wrist flourish spiral!
        res["hand_r_tgt"] = res["hand_r_tgt"] + Vector((0.036 * math.sin(ang), -0.024 * math.sin(ang), 0.028 * math.cos(ang)))
        res["grip_r"] = 'kwak_swirl'
        res["foot_r_z"] = max(res["foot_r_z"], 0.090 * math.sin(deg(max(0.0, -res["foot_r_pitch"]))))
        res["ball_r_flat"] = res["foot_r_pitch"] < -2.0
        return res
    else:
        s = (u - 0.72) / 0.28
        res = blend_pose_dicts(flourish_peak, ready, smoothstep(s))
        res["foot_r_pitch"] = lerp(-16.0, 0.0, smoothstep(min(1.0, s * 1.8)))
        res["foot_r_z"] = max(0.0, 0.090 * math.sin(deg(max(0.0, -res["foot_r_pitch"]))))
        res["ball_r_flat"] = res["foot_r_pitch"] < -2.0
        return res


# ===========================================================================
# SKILL 2 — GOMA PITIKAN SLEEP (Equip 22f, HoldLoop 48f, FlickCast 26f)
# Classic Filipino rubber-band finger-gun aim & snappy elastic twang release!
# ===========================================================================
def eval_goma_hold_loop(u):
    """
    5. AN_C10_Tere_Goma_HoldLoop (1..48, SEAMLESS LOOP f1 == f48!):
    Classic Filipino Goma Pitikan finger-gun aim!
      - Left hand extended boldly straight forward in CRISP L-SHAPE finger-gun holding front of stretched rubber band!
      - Right pinching hand pulled taut back near cheek/shoulder under elastic tension, elbow flared cleanly!
      - Cheek tilted playfully sighting down the rubber band with subtle one-eye aim squint!
      - Long hair swept cleanly behind shoulders despite sideways head yaw (ZERO chest/neck clip!).
    (QA PANEL 2 at f12 -> u = 11/47 ~ 0.2340!)
    """
    w  = u * 2.0 * math.pi
    s1 = math.sin(w)
    c1 = math.cos(w)
    c2 = math.cos(2.0 * w)
    taut = 0.5 - 0.5 * c2              # subtle elastic rubber-band pull breathing!

    return dict(
        pelvis_dx=-0.014 + 0.008 * s1,
        pelvis_dy=0.006,
        pelvis_dz=-0.058 + 0.010 * c2,
        pelvis_pitch=-6.0 - 1.5 * taut,
        pelvis_roll=3.0 + 1.5 * s1,
        pelvis_yaw=-28.0 + 3.0 * s1,   # cool sideways sharpshooter stance!
        spine_pitch=-4.0,
        spine_roll=-3.0 - 1.5 * s1,
        spine_yaw=-14.0 + 2.0 * s1,
        head_pitch=8.0 + 1.5 * taut,
        head_roll=11.0 + 2.0 * s1,     # playful cheek tilt sighting right down the stretched goma band!
        head_yaw=36.0 - 4.0 * s1,      # eyes sighted razor-sharp straight downrange (-Y)!
        clav_lift_l=12.0 + 2.0 * taut,
        clav_lift_r=15.0 + 3.0 * taut,
        clav_fwd_l=20.0,
        clav_fwd_r=-10.0 - 2.0 * taut,
        foot_l_xy=( 0.128, -0.102),
        foot_r_xy=(-0.136,  0.098),
        foot_l_z=0.0, foot_r_z=0.0,
        foot_l_pitch=0.0, foot_r_pitch=0.0,
        foot_l_yaw=10.0, foot_r_yaw=-26.0,
        ball_l_flat=False, ball_r_flat=False,
        knee_l_bias=Vector(( 0.16, -0.41, -0.05)),
        knee_r_bias=Vector((-0.18, -0.35, -0.07)),
        # Left hand EXTENDED BOLDLY FORWARD in crisp Filipino L-shape Goma Pitikan finger-gun!
        # Lower elbow_l_off gives natural hammer-grip forearm roll -> thumb points STRAIGHT UP (+Z), index STRAIGHT FORWARD (-Y)!
        hand_l_tgt=Vector(( 0.036 + 0.004 * s1, -0.354 - 0.006 * taut, 0.716 + 0.008 * c2)),
        elbow_l_off=Vector(( 0.14,  0.04, -0.26)),
        hand_aim_l=Vector((-0.02, -0.99,  0.08)),
        palm_l=Vector((-0.98,  0.04,  0.16)),          # crisp thumbs-UP L-shape finger-gun!
        hand_curl_l=0.95, hand_spread_l=0.06, grip_l='goma_gun',
        # Right pinching hand pulled taut neatly beside right cheek/jaw (extra 1.4cm clearance -> 100% unobstructed cheeky smirk!)
        hand_r_tgt=Vector((-0.142 - 0.005 * s1, -0.122 + 0.015 * taut, 0.710 + 0.009 * c2)),
        elbow_r_off=Vector((-0.31,  0.16, -0.03)),     # crisp elevated archer-style elbow flare!
        hand_aim_r=Vector(( 0.38, -0.90,  0.16)),
        palm_r=Vector(( 0.88,  0.22, -0.42)),
        hand_curl_r=0.66, hand_spread_r=0.38, grip_r='goma_pinch',
        # Cheeky playful one-eye aim squint sighting along the rubber band!
        blink_l=0.0, blink_r=0.42 + 0.06 * taut,
        pouch_out_deg=8.0 + 2.0 * taut, pouch_back_deg=-2.0,
        hair_sway_x=0.10 + 0.06 * s1,
        hair_sway_y=0.08 + 0.04 * taut,
        hair_wave_phase=w,
        hair_wave_amp=0.12,
    )


def eval_goma_equip(u):
    """
    4. AN_C10_Tere_Goma_Equip (1..22, non-loop):
      f1..f10  : Hooks colorful goma rubber band onto extended left thumb & index finger!
      f11..f22 : Pinches back loop w/ right fingers & draws taut back to Goma_HoldLoop aim!
    """
    ready = eval_tere_ready(0.0)
    hold0 = eval_goma_hold_loop(0.0)

    # f9..f10: Hooking rubber band loop cleanly onto left L-shape finger-gun tip!
    hook_band = dict(
        pelvis_dx=0.0, pelvis_dy=-0.006, pelvis_dz=-0.052,
        pelvis_pitch=-8.0, pelvis_roll=2.0, pelvis_yaw=-16.0,
        spine_pitch=-7.0, spine_roll=-2.0, spine_yaw=-6.0,
        head_pitch=-2.0, head_roll=6.0, head_yaw=18.0,
        clav_lift_l=10.0, clav_lift_r=10.0, clav_fwd_l=18.0, clav_fwd_r=20.0,
        foot_l_xy=( 0.128, -0.084), foot_r_xy=(-0.132,  0.080),
        foot_l_z=0.0, foot_r_z=0.0,
        foot_l_pitch=0.0, foot_r_pitch=0.0,
        foot_l_yaw=11.0, foot_r_yaw=-20.0,
        ball_l_flat=False, ball_r_flat=False,
        knee_l_bias=Vector(( 0.16, -0.40, -0.05)),
        knee_r_bias=Vector((-0.17, -0.37, -0.06)),
        hand_l_tgt=Vector(( 0.052, -0.295, 0.706)),
        elbow_l_off=Vector(( 0.25,  0.04, -0.12)),
        hand_aim_l=Vector((-0.06, -0.99,  0.10)),
        palm_l=Vector((-0.98,  0.06, -0.16)),
        hand_curl_l=0.95, hand_spread_l=0.06, grip_l='goma_gun',
        # Right fingers hooking the goma band right onto the left index/thumb tip!
        hand_r_tgt=Vector((-0.025, -0.312, 0.722)),
        elbow_r_off=Vector((-0.26,  0.04, -0.10)),
        hand_aim_r=Vector(( 0.44, -0.88,  0.16)),
        palm_r=Vector(( 0.84,  0.30, -0.44)),
        hand_curl_r=0.64, hand_spread_r=0.38, grip_r='goma_pinch',
        blink_l=0.0, blink_r=0.0,
        pouch_out_deg=7.0, pouch_back_deg=0.0,
        hair_sway_x=0.08, hair_sway_y=0.14,
        hair_wave_phase=1.2, hair_wave_amp=0.14,
    )

    if u < 0.45:
        s = smoothstep(u / 0.45)
        res = blend_pose_dicts(ready, hook_band, s)
        res["grip_l"] = 'goma_gun' if s > 0.35 else 'default'
        res["grip_r"] = 'goma_pinch' if s > 0.35 else 'default'
        return res
    else:
        # f11..f22: Smooth elastic draw back to cheek into Goma_HoldLoop!
        s = ease_out_cubic((u - 0.45) / 0.55)
        return blend_pose_dicts(hook_band, hold0, s)


def eval_goma_flick_cast(u):
    """
    6. AN_C10_Tere_Goma_FlickCast (1..26, non-loop):
      f1..f8   : Extra taut micro-pull & CRISP ELASTIC SNAP RELEASE! Right pinching fingers pop open backward!
      f9..f15  : Left finger-gun hand kicks crisply upward from the snappy *twang!* recoil!
      f16..f26 : Playful cheeky wink/nod recovery to grounded ready stance!
    """
    hold0 = eval_goma_hold_loop(0.0)
    ready = eval_tere_ready(0.0)

    # f4: Crisp extra millimeter elastic anticipation stretch right before snap!
    taut_max = dict(hold0)
    taut_max["pelvis_dz"] = -0.072
    taut_max["hand_r_tgt"] = Vector((-0.132, -0.078, 0.748))
    taut_max["elbow_r_off"] = Vector((-0.33,  0.18,  0.07))
    taut_max["blink_r"] = 0.62

    # f8..f10: CRISP ELASTIC SNAP RELEASE + LEFT HAND *TWANG!* UPWARD RECOIL!
    snap_recoil = dict(hold0)
    snap_recoil["pelvis_dz"] = -0.038
    snap_recoil["pelvis_pitch"] = -1.5
    snap_recoil["spine_pitch"] = 4.0
    snap_recoil["head_pitch"] = 15.0
    snap_recoil["head_roll"] = 7.0
    snap_recoil["clav_lift_l"] = 20.0
    snap_recoil["clav_lift_r"] = 19.0
    # Left finger-gun kicks crisply UPWARD from the snappy elastic twang!
    snap_recoil["hand_l_tgt"] = Vector(( 0.048, -0.338, 0.805))
    snap_recoil["hand_aim_l"] = Vector((-0.02, -0.80,  0.60))
    snap_recoil["palm_l"]     = Vector((-0.98,  0.08, -0.14))
    snap_recoil["grip_l"]     = 'goma_gun'
    # Right pinching fingers POP WIDE OPEN backward-outward!
    snap_recoil["hand_r_tgt"] = Vector((-0.218, -0.024, 0.784))
    snap_recoil["elbow_r_off"] = Vector((-0.31,  0.24,  0.07))
    snap_recoil["hand_aim_r"] = Vector((-0.44, -0.66,  0.60))
    snap_recoil["palm_r"]     = Vector(( 0.78, -0.36, -0.50))
    snap_recoil["hand_curl_r"] = 0.04
    snap_recoil["hand_spread_r"] = 0.94
    snap_recoil["grip_r"]     = 'goma_release'
    snap_recoil["blink_l"] = 0.0
    snap_recoil["blink_r"] = 0.20
    snap_recoil["hair_sway_x"] = 0.36
    snap_recoil["hair_sway_y"] = 0.34

    # f17..f19: Playful cheeky wink & nod!
    wink_nod = dict(ready)
    wink_nod["pelvis_dz"] = -0.044
    wink_nod["head_pitch"] = -4.0
    wink_nod["head_roll"] = -11.0
    wink_nod["head_yaw"] = 10.0
    wink_nod["hand_l_tgt"] = Vector(( 0.145, -0.245, 0.672))
    wink_nod["hand_aim_l"] = Vector(( 0.06, -0.92,  0.38))
    wink_nod["palm_l"]     = Vector((-0.96,  0.06, -0.24))
    wink_nod["grip_l"]     = 'goma_gun'
    wink_nod["hand_r_tgt"] = Vector((-0.205, -0.140, 0.605))
    wink_nod["grip_r"]     = 'grace'
    wink_nod["blink_l"] = 0.0
    wink_nod["blink_r"] = 0.92        # mischievous triumphant wink!
    wink_nod["hair_sway_x"] = -0.16
    wink_nod["hair_sway_y"] = 0.16

    if u < 0.14:
        return blend_pose_dicts(hold0, taut_max, smoothstep(u / 0.14))
    elif u < 0.34:
        # f5..f9: Snappy elastic pop release!
        s = ease_out_cubic((u - 0.14) / 0.20)
        res = blend_pose_dicts(taut_max, snap_recoil, s)
        res["grip_r"] = 'goma_release' if s > 0.25 else 'goma_pinch'
        return res
    elif u < 0.56:
        # f10..f15: Slight recoil settle while keeping finger-gun smoking-cool!
        s = smoothstep((u - 0.34) / 0.22)
        recoil_hold = dict(snap_recoil)
        recoil_hold["hand_l_tgt"] = Vector(( 0.042, -0.348, 0.768))
        recoil_hold["hand_aim_l"] = Vector((-0.02, -0.92,  0.38))
        recoil_hold["hair_sway_y"] = 0.24
        return blend_pose_dicts(snap_recoil, recoil_hold, s)
    elif u < 0.76:
        # f16..f20: Playful cheeky wink & nod!
        s = smoothstep((u - 0.56) / 0.20)
        return blend_pose_dicts(snap_recoil, wink_nod, s)
    else:
        # f21..f26: Smooth return to ready stance!
        return blend_pose_dicts(wink_nod, ready, smoothstep((u - 0.76) / 0.24))


# ===========================================================================
# SKILL 3 — TRUMPO SPINNING TOP (Equip 24f, HoldLoop 48f, SpinCast 32f)
# Authentic Filipino wooden Trumpo winding, cocked stance & explosive whip+pullback!
# ===========================================================================
def eval_trumpo_hold_loop(u):
    """
    8. AN_C10_Tere_Trumpo_HoldLoop (1..48, SEAMLESS LOOP f1 == f48!):
    Authentic Filipino Trumpo champion cocked stance!
      - Sideways athletic crouch eyeing the target asphalt drop spot!
      - Right arm cocked HIGH behind/beside right ear gripping the wound Trumpo!
      - Left hand angled forward sighting the drop spot!
      - Bouncy street-champion weight shift (grounded flat soles, clean hair drape behind raised right arm!).
    """
    w  = u * 2.0 * math.pi
    s1 = math.sin(w)
    c1 = math.cos(w)
    c2 = math.cos(2.0 * w)
    bounce = 0.5 - 0.5 * c2

    return dict(
        pelvis_dx=-0.022 + 0.016 * s1,
        pelvis_dy=0.010 - 0.008 * c1,
        pelvis_dz=-0.094 + 0.016 * c2,
        pelvis_pitch=-12.0 - 2.0 * bounce,
        pelvis_roll=5.0 + 2.0 * s1,
        pelvis_yaw=-26.0 + 4.0 * s1,   # authentic sideways Filipino Trumpo pitching stance!
        spine_pitch=-10.0 - 1.5 * bounce,
        spine_roll=-4.0 - 2.0 * s1,
        spine_yaw=-14.0 + 3.0 * s1,
        head_pitch=16.0 + 2.0 * bounce,
        head_roll=-5.0 - 2.0 * s1,
        head_yaw=36.0 - 5.0 * s1,      # keen eyes locked right down onto the target asphalt drop spot!
        clav_lift_l=10.0 + 2.0 * bounce,
        clav_lift_r=22.0 + 3.0 * bounce,
        clav_fwd_l=20.0,
        clav_fwd_r=-16.0 - 2.0 * s1,
        foot_l_xy=( 0.138, -0.118),
        foot_r_xy=(-0.144,  0.112),
        foot_l_z=0.0, foot_r_z=0.0,
        foot_l_pitch=0.0, foot_r_pitch=0.0,
        foot_l_yaw=10.0, foot_r_yaw=-28.0,
        ball_l_flat=False, ball_r_flat=False,
        knee_l_bias=Vector(( 0.17, -0.42, -0.05)),
        knee_r_bias=Vector((-0.19, -0.34, -0.07)),
        # Left hand angled forward-down sighting the asphalt drop spot!
        hand_l_tgt=Vector(( 0.105 + 0.012 * s1, -0.285 - 0.010 * c1, 0.595 + 0.012 * c2)),
        elbow_l_off=Vector(( 0.25,  0.04, -0.12)),
        hand_aim_l=Vector((-0.16, -0.92, -0.36)),
        palm_l=Vector((-0.78, -0.26, -0.56)),
        hand_curl_l=0.18, hand_spread_l=0.58, grip_l='grace',
        # Right arm COCKED HIGH behind/beside right ear gripping wound wooden Trumpo!
        hand_r_tgt=Vector((-0.236 - 0.010 * s1,  0.022 + 0.012 * c1, 0.848 + 0.018 * c2)),
        elbow_r_off=Vector((-0.30,  0.14, -0.02)),
        hand_aim_r=Vector((-0.10, -0.78,  0.62)),
        palm_r=Vector(( 0.84, -0.34, -0.42)),
        hand_curl_r=0.76, hand_spread_r=0.20, grip_r='trumpo_grip',
        blink_l=0.0, blink_r=0.0,
        pouch_out_deg=10.0 + 2.5 * bounce, pouch_back_deg=-4.0,
        hair_sway_x=0.18 + 0.08 * s1,  # sweeps hair cleanly away from cocked right upperarm w/ silky gravity drape!
        hair_sway_y=0.12 + 0.06 * bounce,
        hair_wave_phase=w,
        hair_wave_amp=0.18,
    )


def eval_trumpo_equip(u):
    """
    7. AN_C10_Tere_Trumpo_Equip (1..24, non-loop):
      f1..f16  : Winds the last tight spirals of tyate string around her wooden Trumpo w/ nimble circling hands!
      f17..f20 : Slips the flattened tansan bottle cap securely between her right fingers!
      f21..f24 : Swings cleanly into the authentic cocked Trumpo_HoldLoop champion stance!
    """
    ready = eval_tere_ready(0.0)
    hold0 = eval_trumpo_hold_loop(0.0)

    def make_wind(s):
        ang = s * 5.0 * math.pi        # 2.5 nimble tight ascending spiral wraps from nail base upward!
        sa, ca = math.sin(ang), math.cos(ang)
        z_climb = lerp(0.562, 0.626, smoothstep(s))  # authentic Filipino Trumpo wind: nail tip -> wider belly!
        r_cone  = lerp(0.032, 0.052, s)
        return dict(
            pelvis_dx=0.008, pelvis_dy=-0.004, pelvis_dz=-0.056 + 0.008 * ca,
            pelvis_pitch=-9.0, pelvis_roll=-2.0, pelvis_yaw=8.0,
            spine_pitch=-9.0, spine_roll=3.0, spine_yaw=-6.0,
            head_pitch=-14.0 + 3.0 * s, head_roll=-6.0, head_yaw=4.0,   # focused happy grin watching her hands wind upward!
            clav_lift_l=10.0, clav_lift_r=12.0, clav_fwd_l=18.0, clav_fwd_r=18.0,
            foot_l_xy=( 0.130, -0.070), foot_r_xy=(-0.130,  0.062),
            foot_l_z=0.0, foot_r_z=0.0,
            foot_l_pitch=0.0, foot_r_pitch=0.0,
            foot_l_yaw=12.0, foot_r_yaw=-16.0,
            ball_l_flat=False, ball_r_flat=False,
            knee_l_bias=Vector(( 0.17, -0.39, -0.06)),
            knee_r_bias=Vector((-0.17, -0.39, -0.06)),
            # Left hand holds wooden Trumpo steady in front of chest (nail tilted slightly upward for authentic wrap!)
            hand_l_tgt=Vector(( 0.062, -0.258, 0.592)),
            elbow_l_off=Vector(( 0.26,  0.08, -0.14)),
            hand_aim_l=Vector((-0.26, -0.94,  0.22)),
            palm_l=Vector((-0.52, -0.18,  0.84)),
            hand_curl_l=0.46, hand_spread_l=0.26, grip_l='trumpo_grip',
            # Right hand orbits briskly upward from the steel nail tip around the conical hardwood belly!
            hand_r_tgt=Vector((-0.048 + r_cone * ca, -0.242 - r_cone * 0.85 * sa, z_climb + 0.012 * sa)),
            elbow_r_off=Vector((-0.28,  0.08, -0.08)),
            hand_aim_r=Vector(( 0.44, -0.84,  0.24)),
            palm_r=Vector(( 0.78, -0.22, -0.58)),
            hand_curl_r=0.66, hand_spread_r=0.22, grip_r='goma_pinch',
            pouch_out_deg=8.0, pouch_back_deg=2.0,
            hair_sway_x=-0.10 * sa, hair_sway_y=0.14,
            hair_wave_phase=ang, hair_wave_amp=0.16,
        )

    tansan_tuck = dict(make_wind(1.0))
    tansan_tuck["pelvis_dz"] = -0.068
    tansan_tuck["head_pitch"] = -5.0
    tansan_tuck["hand_l_tgt"] = Vector(( 0.072, -0.248, 0.622))
    tansan_tuck["hand_r_tgt"] = Vector((-0.092, -0.222, 0.658))  # crisp wedge of tansan cap between index & middle fingers!
    tansan_tuck["grip_r"] = 'trumpo_grip'

    if u < 0.15:
        return blend_pose_dicts(ready, make_wind(0.0), smoothstep(u / 0.15))
    elif u < 0.66:
        return make_wind((u - 0.15) / 0.51)
    elif u < 0.82:
        return blend_pose_dicts(make_wind(1.0), tansan_tuck, smoothstep((u - 0.66) / 0.16))
    else:
        return blend_pose_dicts(tansan_tuck, hold0, ease_out_cubic((u - 0.82) / 0.18))


def eval_trumpo_spin_cast(u):
    """
    9. AN_C10_Tere_Trumpo_SpinCast (1..32, non-loop):
      Iconic Filipino Trumpo WHIP-THROW + STRING SNAP-BACK!
        f1..f8   : Steps forward firmly onto planted flat left foot coiling deep w/ right arm cocked high
        f9..f13  : Whips right arm FAST diagonally downward-forward releasing the wooden Trumpo onto the asphalt!
        f14..f20 : JERKS right hand SHARPLY BACK toward her hip/shoulder (authentic string pull-back sending
                   the Trumpo spinning *matining* on the asphalt!)
        f21..f32 : Proud mischievous grin & upbeat recovery to grounded ready stance!
      (QA PANEL 3 at f14 -> u = 13/31 ~ 0.4194 -> right at explosive string SNAP-BACK jerk!)
    """
    hold0 = eval_trumpo_hold_loop(0.0)
    ready = eval_tere_ready(0.0)

    # f7..f8 (u~0.22): Deep athletic step-in coil before whip!
    step_coil = dict(hold0)
    step_coil["pelvis_dx"] = -0.024
    step_coil["pelvis_dy"] = -0.024
    step_coil["pelvis_dz"] = -0.122
    step_coil["pelvis_pitch"] = -15.0
    step_coil["pelvis_yaw"] = -30.0
    step_coil["spine_pitch"] = -12.0
    step_coil["spine_yaw"] = -18.0
    step_coil["head_pitch"] = 18.0
    step_coil["head_yaw"] = 40.0
    step_coil["foot_l_xy"] = ( 0.140, -0.168)
    step_coil["foot_r_xy"] = (-0.146,  0.146)
    step_coil["hand_l_tgt"] = Vector(( 0.145, -0.315, 0.568))
    step_coil["hand_r_tgt"] = Vector((-0.242,  0.048, 0.872))
    step_coil["elbow_r_off"] = Vector((-0.30,  0.18,  0.04))
    step_coil["hair_sway_x"] = 0.36
    step_coil["hair_sway_y"] = 0.34

    # f11..f12 (u~0.34): FAST DIAGONAL DOWN-FORWARD WHIP RELEASE!
    whip_release = dict(
        pelvis_dx=0.022, pelvis_dy=-0.082, pelvis_dz=-0.142,
        pelvis_pitch=-22.0, pelvis_roll=-4.0, pelvis_yaw=16.0,
        spine_pitch=-18.0, spine_roll=4.0, spine_yaw=18.0,
        head_pitch=16.0, head_roll=-5.0, head_yaw=-26.0,
        clav_lift_l=14.0, clav_lift_r=8.0, clav_fwd_l=-12.0, clav_fwd_r=28.0,
        foot_l_xy=( 0.142, -0.182),
        foot_r_xy=(-0.146,  0.168),
        foot_l_z=0.0, foot_r_z=0.034,
        foot_l_pitch=0.0, foot_r_pitch=-22.0,
        foot_l_yaw=8.0, foot_r_yaw=-14.0,
        ball_l_flat=False, ball_r_flat=True,
        knee_l_bias=Vector(( 0.16, -0.45, -0.04)),
        knee_r_bias=Vector((-0.17, -0.32, -0.10)),
        # Left arm flung wide back-left for athletic counter-torque!
        hand_l_tgt=Vector(( 0.285,  0.032, 0.562)),
        elbow_l_off=Vector(( 0.28,  0.18, -0.10)),
        hand_aim_l=Vector(( 0.82,  0.46, -0.34)),
        palm_l=Vector((-0.24, -0.82, -0.52)),
        hand_curl_l=0.10, hand_spread_l=0.80, grip_l='open',
        # Right arm WHIPPED FAST diagonally downward-forward releasing wooden Trumpo!
        hand_r_tgt=Vector((-0.052, -0.365, 0.422)),
        elbow_r_off=Vector((-0.24, -0.04,  0.04)),
        hand_aim_r=Vector(( 0.12, -0.86, -0.50)),
        palm_r=Vector(( 0.84, -0.26, -0.48)),
        hand_curl_r=0.84, hand_spread_r=0.14, grip_r='trumpo_snap',
        pouch_out_deg=14.0, pouch_back_deg=-9.0,
        hair_sway_x=-0.46, hair_sway_y=0.58,
        hair_wave_phase=2.1, hair_wave_amp=0.34,
    )

    # f14..f18 (Peak at f14 -> u=13/31=0.4194, QA PANEL 3!):
    # ICONIC STRING SNAP-BACK JERK! Right hand yanks sharply back & upward beside right shoulder pulling the taut tyate string!
    string_snapback = dict(
        pelvis_dx=0.014, pelvis_dy=-0.060, pelvis_dz=-0.102,
        pelvis_pitch=-14.0, pelvis_roll=6.0, pelvis_yaw=-18.0,     # chest snaps open with ferocious Filipino Trumpo pullback torque!
        spine_pitch=-7.0, spine_roll=-7.0, spine_yaw=-21.0,
        head_pitch=6.0, head_roll=-10.0, head_yaw=32.0,            # proud eyes locked DOWN at spinning Trumpo on asphalt!
        clav_lift_l=14.0, clav_lift_r=22.0, clav_fwd_l=6.0, clav_fwd_r=-22.0,
        foot_l_xy=( 0.142, -0.182),
        foot_r_xy=(-0.146,  0.168),
        foot_l_z=0.0, foot_r_z=0.028,
        foot_l_pitch=0.0, foot_r_pitch=-18.0,
        foot_l_yaw=8.0, foot_r_yaw=-18.0,
        ball_l_flat=False, ball_r_flat=True,
        knee_l_bias=Vector(( 0.17, -0.44, -0.04)),
        knee_r_bias=Vector((-0.18, -0.34, -0.08)),
        # Left arm flung proudly out-forward-left for dynamic champion balance & open silhouette!
        hand_l_tgt=Vector(( 0.282, -0.158, 0.616)),
        elbow_l_off=Vector(( 0.28,  0.14, -0.10)),
        hand_aim_l=Vector(( 0.80, -0.52, -0.26)),
        palm_l=Vector((-0.24, -0.44, -0.86)),
        hand_curl_l=0.12, hand_spread_l=0.78, grip_l='open',
        # Right hand JERKED SHARPLY BACK-UPWARD beside right shoulder (elbow thrust boldly behind her!) snapping the tansan fist!
        hand_r_tgt=Vector((-0.282,  0.036, 0.682)),
        elbow_r_off=Vector((-0.31,  0.28,  0.10)),
        hand_aim_r=Vector((-0.30, -0.76, -0.58)),                  # fist angled straight down-forward along the unspooling tyate string!
        palm_r=Vector(( 0.86, -0.32,  0.38)),
        hand_curl_r=0.92, hand_spread_r=0.10, grip_r='trumpo_snap',
        pouch_out_deg=14.0, pouch_back_deg=-8.0,
        # Dynamic hair fly-out behind her shoulders reacting to the sharp snap-back!
        hair_sway_x=0.45, hair_sway_y=0.56,
        hair_wave_phase=3.4, hair_wave_amp=0.38,
    )

    # f21..f25: Proud cheeky grin admiration beat watching Trumpo spin *matining*!
    proud_grin = dict(string_snapback)
    proud_grin["pelvis_dy"] = -0.038
    proud_grin["pelvis_dz"] = -0.052
    proud_grin["pelvis_pitch"] = -8.0
    proud_grin["spine_pitch"] = 2.0
    proud_grin["head_pitch"] = -2.0
    proud_grin["head_roll"] = -12.0
    proud_grin["foot_r_z"] = 0.0
    proud_grin["foot_r_pitch"] = 0.0
    proud_grin["ball_r_flat"] = False
    proud_grin["hand_r_tgt"] = Vector((-0.228, -0.072, 0.618))
    proud_grin["hand_l_tgt"] = Vector(( 0.235, -0.145, 0.568))
    proud_grin["hair_sway_x"] = 0.14
    proud_grin["hair_sway_y"] = 0.22

    if u < 0.23:
        # f1..f8: Steps forward firmly into deep Trumpo coil
        s = smoothstep(u / 0.23)
        res = blend_pose_dicts(hold0, step_coil, s)
        res["foot_l_z"] = 0.030 * math.sin(s * math.pi)
        return res
    elif u < 0.35:
        # f9..f12: Fast diagonal downward-forward whip-throw!
        s = ease_out_cubic((u - 0.23) / 0.12)
        res = blend_pose_dicts(step_coil, whip_release, s)
        res["foot_r_z"] = max(res["foot_r_z"], 0.092 * math.sin(deg(max(0.0, -res["foot_r_pitch"]))))
        res["ball_r_flat"] = res["foot_r_pitch"] < -2.0
        return res
    elif u < 0.48:
        # f13..f16: SHARP STRING SNAP-BACK JERK! (QA Panel 3 at f14 -> u=0.4194 is RIGHT at crisp peak snap!)
        s = ease_out_cubic(min(1.0, (u - 0.35) / 0.07))
        res = blend_pose_dicts(whip_release, string_snapback, s)
        res["foot_r_z"] = max(res["foot_r_z"], 0.092 * math.sin(deg(max(0.0, -res["foot_r_pitch"]))))
        res["ball_r_flat"] = res["foot_r_pitch"] < -2.0
        return res
    elif u < 0.68:
        # f17..f22: Holds snappy pullback & rises with proud champion grin!
        s = smoothstep((u - 0.48) / 0.20)
        res = blend_pose_dicts(string_snapback, proud_grin, s)
        res["foot_r_pitch"] = lerp(-18.0, 0.0, smoothstep(min(1.0, s * 1.7)))
        res["foot_r_z"] = max(0.0, 0.092 * math.sin(deg(max(0.0, -res["foot_r_pitch"]))))
        res["ball_r_flat"] = res["foot_r_pitch"] < -2.0
        return res
    else:
        # f23..f32: Upbeat bounce back to grounded ready stance!
        return blend_pose_dicts(proud_grin, ready, smoothstep((u - 0.68) / 0.32))


# ===========================================================================
# 3 SHARED TARGET CLIPS (ALL 3 SEAMLESS LOOPS, proportional=True!)
# Portable across ALL 12 Canonical Youngstars (skirt/cape/hair/pouch safe!)
# ===========================================================================
def eval_target_kwak_tethered(u):
    """
    10. AN_C10_Tere_Target_Kwak_Tethered (1..32, SEAMLESS LOOP f1 == f32, proportional=True):
    Caught in Dr. Kwak-Kwak's human knot!
      - Arms awkwardly crossed & bound inward near chest/torso (clean wrist separation, zero self-clip!)
      - Shoulders twisted & hunched inward, straining backward & sideways trying to untangle their wrists!
      - Wide braced feet firmly flat on the street resisting the tie-dye tether pull!
    (QA PANEL 4 at f10 -> u = 9/31 ~ 0.2903 on witness C09_Manoy!)
    """
    w  = u * 2.0 * math.pi
    s1 = math.sin(w)
    c1 = math.cos(w)
    s2 = math.sin(2.0 * w)
    c2 = math.cos(2.0 * w)
    # Two brisk tug-strains per loop (leftward yank & rightward yank against the knot!)
    strain = 0.5 - 0.5 * c2

    return dict(
        proportional=True,
        pelvis_dx=0.034 * s1,
        pelvis_dy=0.044 + 0.022 * strain,            # visibly HEAVING BACKWARD fighting Dr. Kwak-Kwak's knot!
        pelvis_dz=-0.086 - 0.018 * strain,
        pelvis_pitch=11.0 + 5.0 * strain,            # leaning sharply back resisting the tether pull!
        pelvis_roll=-9.5 * s1,
        pelvis_yaw=21.0 * s1,
        spine_pitch=-12.0 - 4.5 * strain,            # upper back hunched around Dr. Kwak-Kwak human-knot bound wrists!
        spine_roll=13.0 * s1,
        spine_yaw=-32.0 * s1,                        # twisting shoulders deeply like an authentic Dr. Kwak-Kwak human knot!
        head_pitch=-7.0 + 11.0 * c2,                 # straining against the tie-dye tether!
        head_roll=-16.0 * s1,
        head_yaw=24.0 * s1,
        clav_lift_l=18.0 + 4.5 * strain,
        clav_lift_r=18.0 + 4.5 * strain,
        clav_fwd_l=25.0 + 3.0 * strain,
        clav_fwd_r=25.0 + 3.0 * strain,
        # Wide braced feet digging into asphalt resisting the tether pull (grounded flat soles!)
        foot_l_xy=( 0.150, -0.095),
        foot_r_xy=(-0.150,  0.072),
        foot_l_z=0.0, foot_r_z=0.0,
        foot_l_pitch=0.0, foot_r_pitch=0.0,
        foot_l_yaw=16.0, foot_r_yaw=-18.0,
        ball_l_flat=False, ball_r_flat=False,
        knee_l_bias=Vector(( 0.21, -0.40, -0.05)),
        knee_r_bias=Vector((-0.21, -0.40, -0.05)),
        # Arms AWKWARDLY CROSSED & BOUND INWARD near chest (alternating over-under Dr. Kwak-Kwak knot struggle!)
        hand_l_tgt=Vector((-0.038 + 0.032 * s1, -0.175 + 0.014 * strain, 0.536 + 0.018 * c1 - 0.012 * strain)),
        elbow_l_off=Vector(( 0.29,  0.06, -0.02)),   # elbows angled awkwardly wide straining outward!
        hand_aim_l=Vector((-0.86, -0.40,  0.30)),
        palm_l=Vector((-0.22,  0.88, -0.40)),
        hand_curl_l=0.82, hand_spread_l=0.22, grip_l='tether_strain',
        hand_r_tgt=Vector(( 0.038 + 0.032 * s1, -0.222 + 0.014 * strain, 0.568 - 0.016 * c1 - 0.012 * strain)),
        elbow_r_off=Vector((-0.28,  0.06,  0.00)),
        hand_aim_r=Vector(( 0.86, -0.38, -0.32)),
        palm_r=Vector(( 0.22,  0.88,  0.40)),
        hand_curl_r=0.82, hand_spread_r=0.22, grip_r='tether_strain',
        blink_l=0.35 + 0.35 * strain,
        blink_r=0.35 + 0.35 * strain,
        pouch_out_deg=11.0 + 3.0 * strain, pouch_back_deg=-5.0 * strain,
        skirt_billow=12.5 + 2.5 * strain, skirt_swish_yaw=8.0 * s1,
        skirt_wave_phase=w, skirt_wave_amp=2.6,
        hair_sway_x=-0.28 * c1, hair_sway_y=0.18 + 0.08 * strain,
        hair_wave_phase=w, hair_wave_amp=0.22,
    )


def eval_target_goma_sleep(u):
    """
    11. AN_C10_Tere_Target_Goma_Sleep (1..40, SEAMLESS LOOP f1 == f40, proportional=True):
    Lulled to sleep standing up by Goma Pitikan!
      - Relaxed slouched knees & slumped rounded shoulders
      - Completely LIMP gently dangling arms swaying softly with breathing
      - Head drooping HEAVILY forward onto chest swaying softly side-to-side in a peaceful sleepy bob!
      - Eyes peacefully shut (blink = 1.0) — instant TPS readability!
    (QA PANEL 5 at f14 -> u = 13/39 = 0.3333 on witness C05_Oriang!)
    """
    w  = u * 2.0 * math.pi
    s1 = math.sin(w)
    c1 = math.cos(w)
    s2 = math.sin(2.0 * w)
    c2 = math.cos(2.0 * w)
    # Slow sleepy inhale/exhale & heavy head-nod droop!
    nod = 0.5 - 0.5 * c2

    return dict(
        proportional=True,
        pelvis_dx=0.018 * s1,
        pelvis_dy=0.004 * c1,
        pelvis_dz=-0.058 - 0.012 * nod,              # soft slouched sleepy knees!
        pelvis_pitch=-8.0 - 2.0 * nod,
        pelvis_roll=-4.0 * s1,
        pelvis_yaw=4.0 * s1,
        spine_pitch=-16.0 - 4.0 * nod,               # heavy relaxed forward slouch!
        spine_roll=5.5 * s1,
        spine_yaw=-5.0 * s1,
        head_pitch=-38.0 - 9.0 * nod,                # head drooping HEAVILY forward onto chest!
        head_roll=15.0 * s1,                         # swaying softly side-to-side in peaceful sleepy bob!
        head_yaw=13.0 * math.sin(w - 0.55),
        clav_lift_l=-9.0 - 2.0 * nod,                # heavy relaxed drooping shoulders!
        clav_lift_r=-9.0 - 2.0 * nod,
        clav_fwd_l=14.0 + 2.0 * nod,
        clav_fwd_r=14.0 + 2.0 * nod,
        foot_l_xy=( 0.114, -0.032),
        foot_r_xy=(-0.114,  0.036),
        foot_l_z=0.0, foot_r_z=0.0,
        foot_l_pitch=0.0, foot_r_pitch=0.0,
        foot_l_yaw=8.0, foot_r_yaw=-10.0,
        ball_l_flat=False, ball_r_flat=False,
        knee_l_bias=Vector(( 0.14, -0.38, -0.07)),
        knee_r_bias=Vector((-0.14, -0.38, -0.07)),
        # COMPLETELY LIMP heavy dangling arms hanging straight down past hips/skirt (ZERO stiff elbow bend, ZERO skirt clip!)
        hand_l_tgt=Vector(( 0.168 + 0.016 * s1, -0.102 - 0.014 * nod, 0.364 - 0.012 * nod)),
        elbow_l_off=Vector(( 0.14,  0.08, -0.26)),
        hand_aim_l=Vector((-0.05, -0.12, -0.99)),    # dangling straight limp toward concrete!
        palm_l=Vector((-0.94,  0.22, -0.10)),
        hand_curl_l=0.22, hand_spread_l=0.16, grip_l='sleep_limp',
        hand_r_tgt=Vector((-0.168 + 0.016 * s1, -0.098 - 0.014 * nod, 0.364 - 0.012 * nod)),
        elbow_r_off=Vector((-0.14,  0.08, -0.26)),
        hand_aim_r=Vector(( 0.05, -0.12, -0.99)),
        palm_r=Vector(( 0.94,  0.22, -0.10)),
        hand_curl_r=0.22, hand_spread_r=0.16, grip_r='sleep_limp',
        blink_l=1.0, blink_r=1.0,                    # peacefully fast asleep!
        pouch_out_deg=7.0, pouch_back_deg=4.0,
        skirt_billow=8.5, skirt_swish_yaw=2.5 * s1,
        skirt_wave_phase=w, skirt_wave_amp=1.0,
        # Soft relaxed gravity hair drape behind upper back even when deeply slouched forward!
        hair_sway_x=-0.10 * c1, hair_sway_y=0.06,
        hair_wave_phase=w, hair_wave_amp=0.06,
    )


def eval_target_trumpo_dizzy(u):
    """
    12. AN_C10_Tere_Target_Trumpo_Dizzy (1..36, SEAMLESS LOOP f1 == f36, proportional=True):
    Spinning-top vertigo!
      - Wide unsteady wobbly stance swaying in a loose figure-8 circle!
      - Right hand clutching forehead/temple (head-relative tracking = clean clearance across ALL 12 kids!)
      - Left arm waving slowly wide out-left to keep balance!
      - Head circling dizzily with woozy half-lidded eyes!
    (QA PANEL 6 at f12 -> u = 11/35 ~ 0.3143 on witness C06_Paeng!)
    """
    w  = u * 2.0 * math.pi
    s1 = math.sin(w)
    c1 = math.cos(w)
    s2 = math.sin(2.0 * w)
    c2 = math.cos(2.0 * w)

    return dict(
        proportional=True,
        # Loose figure-8 Lissajous vertigo sway!
        pelvis_dx=0.052 * s1,
        pelvis_dy=0.026 * s2,
        pelvis_dz=-0.058 + 0.016 * c2,
        pelvis_pitch=-4.0 + 7.0 * c1,
        pelvis_roll=-10.0 * s1,
        pelvis_yaw=13.0 * s1,
        spine_pitch=-4.0 + 8.0 * math.cos(w - 0.5),
        spine_roll=14.5 * math.sin(w - 0.35),
        spine_yaw=-15.0 * math.cos(w - 0.3),
        # Head circling smoothly in a woozy vertigo cone!
        head_pitch=-4.0 + 12.0 * c1,
        head_roll=18.0 * s1,
        head_yaw=20.0 * math.sin(w - 0.6),
        clav_lift_l=12.0 + 5.0 * s1,
        clav_lift_r=19.0 + 3.0 * c1,
        clav_fwd_l=4.0,
        clav_fwd_r=18.0,
        # Wide unsteady wobbly stance (flat grounded soles!)
        foot_l_xy=( 0.162, -0.058),
        foot_r_xy=(-0.162,  0.062),
        foot_l_z=0.0, foot_r_z=0.0,
        foot_l_pitch=0.0, foot_r_pitch=0.0,
        foot_l_yaw=18.0, foot_r_yaw=-18.0,
        ball_l_flat=False, ball_r_flat=False,
        knee_l_bias=Vector(( 0.22, -0.38, -0.06)),
        knee_r_bias=Vector((-0.22, -0.38, -0.06)),
        # Left arm waving slowly wide out-left desperately trying to keep balance!
        hand_l_tgt=Vector(( 0.312 + 0.036 * s1, -0.100 + 0.055 * c1, 0.635 + 0.065 * s2)),
        elbow_l_off=Vector(( 0.28,  0.12, -0.10)),
        hand_aim_l=Vector(( 0.88, -0.32,  0.30 + 0.26 * s2)),
        palm_l=Vector((-0.18, -0.30, -0.94)),
        hand_curl_l=0.10, hand_spread_l=0.86, grip_l='open',
        # Right hand CLUTCHING UPPER FOREHEAD/TEMPLE (tracked cleanly relative to posed head -> unobstructed dizzy grin!)
        hand_r_tgt=Vector((-0.125, -0.118, 0.840)),   # fallback only
        hand_r_head_off=Vector((-0.126, -0.118, 0.072)),
        elbow_r_off=Vector((-0.30, -0.06,  0.02)),    # crisp raised elbow framing dizzy temple clutch!
        hand_aim_r=Vector(( 0.66, -0.30,  0.68)),
        palm_r=Vector(( 0.68,  0.66, -0.32)),         # open palm curving cleanly toward upper forehead/temple!
        hand_curl_r=0.20, hand_spread_r=0.34, grip_r='dizzy_temple',
        blink_l=0.45 + 0.25 * abs(s1),
        blink_r=0.55 + 0.25 * abs(c1),
        pouch_out_deg=10.0 + 3.0 * abs(s1), pouch_back_deg=3.0 * c1,
        skirt_billow=12.0 + 2.5 * abs(s1), skirt_swish_yaw=9.0 * s1,
        skirt_wave_phase=w, skirt_wave_amp=2.8,
        hair_sway_x=-0.30 * c1, hair_sway_y=0.16 + 0.08 * abs(s1),
        hair_wave_phase=w, hair_wave_amp=0.22,
    )


# ---------------------------------------------------------------------------
# Clip Registries & Exportable Evaluator Getters (for Unity multi-kid exporter!)
# Tuple: (action_name, n_frames, eval_fn, is_loop, check_all_frames_grounded)
# ---------------------------------------------------------------------------
TERE_CLIPS = [
    ("AN_C10_Tere_Kwak_Equip",       22, eval_kwak_equip,       False, True),
    ("AN_C10_Tere_Kwak_HoldLoop",    48, eval_kwak_hold_loop,   True,  True),
    ("AN_C10_Tere_Kwak_TossCast",    28, eval_kwak_toss_cast,   False, True),
    ("AN_C10_Tere_Goma_Equip",       22, eval_goma_equip,       False, True),
    ("AN_C10_Tere_Goma_HoldLoop",    48, eval_goma_hold_loop,   True,  True),
    ("AN_C10_Tere_Goma_FlickCast",   26, eval_goma_flick_cast,  False, True),
    ("AN_C10_Tere_Trumpo_Equip",     24, eval_trumpo_equip,     False, True),
    ("AN_C10_Tere_Trumpo_HoldLoop",  48, eval_trumpo_hold_loop, True,  True),
    ("AN_C10_Tere_Trumpo_SpinCast",  32, eval_trumpo_spin_cast, False, True),
]

TARGET_CLIPS = [
    ("AN_C10_Tere_Target_Kwak_Tethered", 32, eval_target_kwak_tethered, True, True),
    ("AN_C10_Tere_Target_Goma_Sleep",    40, eval_target_goma_sleep,    True, True),
    ("AN_C10_Tere_Target_Trumpo_Dizzy",  36, eval_target_trumpo_dizzy,  True, True),
]


def get_tere_action_evaluators():
    """Return {action_name: (n_frames, eval_fn, is_loop)} for all 9 C10_Tere hero skill clips."""
    return {name: (n_f, fn, loop) for name, n_f, fn, loop, _ in TERE_CLIPS}


def get_shared_target_evaluators():
    """Return {action_name: (n_frames, eval_fn, is_loop)} for all 3 shared target clips portable to all 12 Youngstars."""
    return {name: (n_f, fn, loop) for name, n_f, fn, loop, _ in TARGET_CLIPS}


# ---------------------------------------------------------------------------
# Baking + Programmatic Self-QA Engine (Incl. Hair-vs-Torso, Skirt-vs-Thigh & Floor Audit!)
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


def _extract_hair_and_chest_indices(mesh):
    """Extract long-hair curtain vertices (hair_*_01..04) and front chest/neck vertices for C10_Tere hair-clip audit."""
    if mesh is None or not mesh.vertex_groups:
        return [], []
    vg_names = {vg.index: vg.name for vg in mesh.vertex_groups}
    hair_idx = []
    chest_idx = []
    for v in mesh.data.vertices:
        hw = sum(g.weight for g in v.groups if vg_names[g.group].startswith("hair_") and vg_names[g.group] != "hair_root")
        tw = sum(g.weight for g in v.groups if vg_names[g.group].startswith(("spine_", "clavicle_")))
        if hw > 0.45:
            hair_idx.append(v.index)
        elif tw > 0.55 and v.co.y < 0.01:   # front tie-dye chest!
            chest_idx.append(v.index)
    return hair_idx, chest_idx


def _measure_hair_back_clearance(arm, mesh, eval_mesh, hair_idx):
    """
    Measure minimum signed distance of C10_Tere's long-hair curtain vertices behind the spine centerline
    in torso-back coordinates! Strictly positive means hair drapes cleanly BEHIND her chest & neck (ZERO chest clipping!).
    """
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
        # Interpolate spine axis at this hair vertex's height
        t = clamp((0.76 - p.z) / 0.24, 0.0, 1.0)
        sp_ref = lerp_vec(sp5_pos, sp2_pos, t)
        d_back = (p - sp_ref).dot(torso_back)
        if d_back < min_back:
            min_back = d_back
    return min_back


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
    hair_idx, _ = _extract_hair_and_chest_indices(mesh)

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
        ev.to_mesh_clear()

        if min_z < worst_floor_pen:
            worst_floor_pen = min_z
            worst_pen_frame = f

        is_flat_stand = (
            (params.get("foot_l_z", 0.0) <= 0.008 and abs(params.get("foot_l_pitch", 0.0)) < 18.0)
            or (params.get("foot_r_z", 0.0) <= 0.008 and abs(params.get("foot_r_pitch", 0.0)) < 18.0)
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

    print(
        f"  [QA] {action_name:40s} | {n_frames:2d}f | sc={scale_fc} | seam={seam_max:.6f}m | "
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

    return dict(
        action=action_name, frames=n_frames, is_loop=is_loop, scale_fcurves=scale_fc,
        seam_m=round(seam_max, 6), max_wrist_twist_deg=round(max_wrist_twist_deg, 1),
        max_elbow_angle_deg=round(max_elbow_angle_deg, 1),
        min_knee_angle_deg=round(min_knee_bend_deg, 1), max_knee_angle_deg=round(max_knee_angle_deg, 1),
        standing_min_z_err=round(standing_min_z_err, 4), worst_floor_pen=round(worst_floor_pen, 4),
        max_skirt_seg_deg=round(max_skirt_seg_deg, 1),
        min_skirt_clear_mm=round(min_skirt_clear_m * 1000.0, 1) if min_skirt_clear_m is not None else None,
        min_hair_back_mm=round(min_hair_back_m * 1000.0, 1) if min_hair_back_m is not None else None,
    )


# ---------------------------------------------------------------------------
# Stylized Filipino Showcase Props for C10_Tere QA Contact Sheet (COL_Props_Tere)
#   1. Dr. Kwak-Kwak Tie-Dye Woven Knot Orb
#   2. Goma Pitikan Stretched Colorful Rubber Band (live-spanned L-gun -> R-pinch!)
#   3. Authentic Filipino Wooden Trumpo + Steel Pako + Taut Tyate String + Tansan Cap
#   4. Dr. Kwak-Kwak Bound-Wrist Tie-Dye Knot Tether Wrap (for Panel 4 witness)
#   5. Floating Pastel Sleep Zzz & Golden Dizzy Vertigo Halo (for Panels 5 & 6 witnesses)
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
    """Sweep a clean manifold circular tube along a 3D polyline (for braided cords, goma bands, trumpo string)."""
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


def build_kwak_knot_orb(col_props):
    """Build Dr. Kwak-Kwak's vibrant saturated braided tie-dye knot orb (resting at Z=0 bottom in local space)."""
    mat_mag  = make_principled_mat("MAT_Kwak_Magenta",  (0.96, 0.08, 0.52), roughness=0.30, coat=0.40, emission_color=(0.96, 0.10, 0.54), emission_strength=0.26)
    mat_teal = make_principled_mat("MAT_Kwak_Teal",     (0.04, 0.78, 0.88), roughness=0.30, coat=0.40, emission_color=(0.04, 0.80, 0.90), emission_strength=0.26)
    mat_gold = make_principled_mat("MAT_Kwak_SunGold",  (0.99, 0.68, 0.04), roughness=0.28, coat=0.40, emission_color=(0.99, 0.72, 0.06), emission_strength=0.24)
    mat_core = make_principled_mat("MAT_Kwak_CoreGlow", (0.58, 0.16, 0.96), roughness=0.22, coat=0.50, emission_color=(0.66, 0.26, 1.00), emission_strength=0.55)

    root = bpy.data.objects.new("PROP_Kwak_Orb_Root", None)
    root.empty_display_type = 'PLAIN_AXES'
    root.empty_display_size = 0.04
    link_exclusively(root, col_props)

    bm = bmesh.new()
    ret_c = bmesh.ops.create_uvsphere(
        bm, u_segments=16, v_segments=12, radius=KWAK_ORB_RAD * 0.64,
        matrix=Matrix.Translation((0.0, 0.0, KWAK_ORB_RAD)),
    )
    for v in ret_c["verts"]:
        for f in v.link_faces:
            f.smooth = True
            f.material_index = 3

    for k_idx, (phase, m_idx) in enumerate(((0.0, 0), (2.094, 1), (4.189, 2))):
        pts = []
        n_pts = 48
        for i in range(n_pts):
            t = 2.0 * math.pi * i / n_pts
            x = (math.sin(t + phase) + 2.0 * math.sin(2.0 * (t + phase))) * (KWAK_ORB_RAD * 0.36)
            y = (math.cos(t + phase) - 2.0 * math.cos(2.0 * (t + phase))) * (KWAK_ORB_RAD * 0.36)
            z = KWAK_ORB_RAD + (-math.sin(3.0 * (t + phase))) * (KWAK_ORB_RAD * 0.44)
            pts.append(Vector((x, y, z)))
        _add_tube_along_points(bm, pts, radius=9.2 * MM, segs=10, mat_idx=m_idx, closed=True)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("SM_Prop_Kwak_KnotOrb")
    bm.to_mesh(me)
    bm.free()
    for m in (mat_mag, mat_teal, mat_gold, mat_core):
        me.materials.append(m)
    ob = bpy.data.objects.new("SM_Prop_Kwak_KnotOrb", me)
    link_exclusively(ob, col_props)
    ob.parent = root
    return root


def build_trumpo_prop(col_props):
    """Build Tere's authentic Filipino turned-hardwood Trumpo spinning top (steel pako tip at Z=0.000m!)."""
    mat_wood  = make_principled_mat("MAT_Trumpo_GuavaWood", (0.76, 0.50, 0.24), roughness=0.34, coat=0.55)
    mat_red   = make_principled_mat("MAT_Trumpo_RedBand",   (0.92, 0.14, 0.16), roughness=0.22, coat=0.80)
    mat_gold  = make_principled_mat("MAT_Trumpo_GoldBand",  (0.98, 0.80, 0.12), roughness=0.22, coat=0.80)
    mat_teal  = make_principled_mat("MAT_Trumpo_TealBand",  (0.10, 0.76, 0.80), roughness=0.24, coat=0.75)
    mat_steel = make_principled_mat("MAT_Trumpo_SteelPako", (0.86, 0.88, 0.92), roughness=0.18, metallic=0.95)
    mat_glow  = make_principled_mat("MAT_Trumpo_SpinRing",  (0.99, 0.88, 0.28), roughness=0.20, emission_color=(1.0, 0.84, 0.22), emission_strength=0.90)

    root = bpy.data.objects.new("PROP_Trumpo_Root", None)
    root.empty_display_type = 'PLAIN_AXES'
    root.empty_display_size = 0.04
    link_exclusively(root, col_props)

    # Lathe profile for authentic teardrop Filipino Trumpo! (z_mm, radius_mm, mat_idx)
    profile = [
        ( 0.0,  0.6, 4),   # sharp steel pako nail tip touching asphalt Z=0.000m!
        ( 5.0,  3.2, 4),
        (16.0,  4.2, 4),   # nail shoulder entering hardwood base
        (18.0, 12.0, 0),
        (28.0, 21.0, 0),
        (38.0, 29.0, 3),   # bright teal stripe!
        (46.0, 34.0, 0),
        (56.0, 37.0, 1),   # bold racing red equator band!
        (65.0, 36.0, 2),   # bright sunny gold stripe!
        (74.0, 31.0, 0),
        (82.0, 22.0, 0),
        (87.0, 11.0, 1),   # top button crown!
        (92.0,  7.0, 1),
        (94.0,  0.5, 1),
    ]
    bm = bmesh.new()
    n_seg = 24
    rings = []
    for z_mm, r_mm, _ in profile:
        ring = []
        for i in range(n_seg):
            a = 2.0 * math.pi * i / n_seg
            ring.append(bm.verts.new((r_mm * MM * math.cos(a), r_mm * MM * math.sin(a), z_mm * MM)))
        rings.append(ring)

    for r_i in range(len(profile) - 1):
        m_idx = profile[r_i + 1][2]
        for i in range(n_seg):
            ni = (i + 1) % n_seg
            f = bm.faces.new((rings[r_i][i], rings[r_i][ni], rings[r_i + 1][ni], rings[r_i + 1][i]))
            f.smooth = True
            f.material_index = m_idx

    # Stylized golden spin-whirl streak rings around the spinning Trumpo so rapid spin reads immediately!
    for z_r, rad_r in ((48.0 * MM, 56.0 * MM), (62.0 * MM, 68.0 * MM)):
        arc_pts = []
        for i in range(28):
            a = 2.0 * math.pi * (i / 27.0) * 0.82
            arc_pts.append(Vector((rad_r * math.cos(a), rad_r * math.sin(a), z_r)))
        _add_tube_along_points(bm, arc_pts, radius=2.6 * MM, segs=8, mat_idx=5, closed=False)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("SM_Prop_Trumpo_Top")
    bm.to_mesh(me)
    bm.free()
    for m in (mat_wood, mat_red, mat_gold, mat_teal, mat_steel, mat_glow):
        me.materials.append(m)
    ob = bpy.data.objects.new("SM_Prop_Trumpo_Top", me)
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


def build_sleep_and_dizzy_props(col_props):
    """Build tasteful stylized 3D floating Zzz sleep markers & golden Trumpo vertigo halo for target QA panels."""
    mat_zzz   = make_principled_mat("MAT_Sleep_Zzz",   (0.76, 0.70, 0.99), roughness=0.25, emission_color=(0.76, 0.72, 1.00), emission_strength=0.65)
    mat_halo  = make_principled_mat("MAT_Dizzy_Halo",  (0.99, 0.84, 0.16), roughness=0.22, emission_color=(1.00, 0.86, 0.18), emission_strength=0.75)
    mat_star  = make_principled_mat("MAT_Dizzy_Star",  (0.18, 0.88, 0.96), roughness=0.20, emission_color=(0.22, 0.90, 1.00), emission_strength=0.80)

    # 1. Three stepped cartoon 3D 'Z' tiles floating gently up-right above sleeping witness!
    zzz_root = bpy.data.objects.new("PROP_Sleep_Zzz_Root", None)
    zzz_root.empty_display_type = 'PLAIN_AXES'
    zzz_root.empty_display_size = 0.04
    link_exclusively(zzz_root, col_props)

    bm = bmesh.new()
    for cx, cz, sc in ((0.0, 0.0, 0.026), (0.040, 0.044, 0.036), (0.088, 0.096, 0.048)):
        th = sc * 0.28
        # Top horizontal bar, diagonal slash, bottom horizontal bar forming crisp 3D 'Z' facing -Y!
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((cx, 0.0, cz + sc * 0.45)) @ Matrix.Diagonal((sc, th, th, 1.0)))
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((cx, 0.0, cz - sc * 0.45)) @ Matrix.Diagonal((sc, th, th, 1.0)))
        bmesh.ops.create_cube(
            bm, size=1.0,
            matrix=Matrix.Translation((cx, 0.0, cz)) @ Euler((0.0, deg(42.0), 0.0), 'XYZ').to_matrix().to_4x4() @ Matrix.Diagonal((sc * 1.18, th, th, 1.0))
        )
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me_z = bpy.data.meshes.new("SM_Prop_Sleep_Zzz")
    bm.to_mesh(me_z)
    bm.free()
    me_z.materials.append(mat_zzz)
    ob_z = bpy.data.objects.new("SM_Prop_Sleep_Zzz", me_z)
    link_exclusively(ob_z, col_props)
    ob_z.parent = zzz_root

    # 2. Orbiting vertigo spiral ring + 3 comic 3D stars floating cleanly above dizzy witness's head!
    dizzy_root = bpy.data.objects.new("PROP_Dizzy_Halo_Root", None)
    dizzy_root.empty_display_type = 'PLAIN_AXES'
    dizzy_root.empty_display_size = 0.04
    link_exclusively(dizzy_root, col_props)

    bm = bmesh.new()
    # Slightly tilted looping golden orbit ring
    orbit_pts = []
    for i in range(44):
        a = 2.0 * math.pi * i / 44
        r = 0.125 + 0.014 * math.sin(2.0 * a)
        orbit_pts.append(Vector((r * math.cos(a), r * math.sin(a), 0.015 * math.sin(a))))
    _add_tube_along_points(bm, orbit_pts, radius=4.2 * MM, segs=8, mat_idx=0, closed=True)

    # 3 crisp diamond/star sparkles orbiting around the vertigo ring
    for k in range(3):
        a = 2.0 * math.pi * k / 3.0 + 0.4
        sp_pos = Vector((0.132 * math.cos(a), 0.132 * math.sin(a), 0.018 * math.sin(a)))
        ret_s = bmesh.ops.create_icosphere(
            bm, subdivisions=1, radius=14.0 * MM,
            matrix=Matrix.Translation(sp_pos) @ Matrix.Diagonal((1.0, 1.0, 1.45, 1.0)),
        )
        for v in ret_s["verts"]:
            for f in v.link_faces:
                f.material_index = 1

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me_d = bpy.data.meshes.new("SM_Prop_Dizzy_Halo")
    bm.to_mesh(me_d)
    bm.free()
    me_d.materials.append(mat_halo)
    me_d.materials.append(mat_star)
    ob_d = bpy.data.objects.new("SM_Prop_Dizzy_Halo", me_d)
    link_exclusively(ob_d, col_props)
    ob_d.parent = dizzy_root

    return zzz_root, dizzy_root


def set_hierarchy_visible(root_obj, visible):
    if root_obj is None:
        return
    root_obj.hide_viewport = not visible
    root_obj.hide_render = not visible
    for ch in root_obj.children:
        set_hierarchy_visible(ch, visible)


def place_kwak_orb_in_hand(orb_root, arm):
    """Seat Dr. Kwak-Kwak's tie-dye knot orb cleanly ABOVE Tere's upturned cupped right palm (zero finger penetration!)."""
    pb_r = arm.pose.bones["hand_r"]
    mr = arm.matrix_world @ pb_r.matrix
    palm_p = mr.translation + mr.to_3x3().col[1].normalized() * 0.040 + Vector((-0.004, -0.008, 0.030))
    orb_root.location = palm_p
    orb_root.rotation_euler = Euler((deg(8.0), deg(-10.0), deg(18.0)), 'XYZ')


def update_goma_rubber_band(band_obj, arm):
    """Build stretched colorful Filipino goma rubber band live between Tere's left L-gun finger tips & right pinching fingers!"""
    pb_idx_l = arm.pose.bones["index_03_l"]
    pb_thm_l = arm.pose.bones["thumb_03_l"]
    pb_idx_r = arm.pose.bones["index_02_r"]
    pb_thm_r = arm.pose.bones["thumb_02_r"]

    p_idx_l = arm.matrix_world @ pb_idx_l.tail
    p_thm_l = arm.matrix_world @ pb_thm_l.tail
    p_pinch = lerp_vec(arm.matrix_world @ pb_idx_r.tail, arm.matrix_world @ pb_thm_r.tail, 0.5)

    bm = bmesh.new()
    # Closed elastic band loop stretching cleanly from left index tip -> right pinch -> left thumb tip -> left index tip!
    # Double-stranded vibrant neon-pink & bright-yellow rubber band so it pops crisply at TPS camera distance!
    loop_pts = [
        p_idx_l,
        lerp_vec(p_idx_l, p_pinch, 0.5) + Vector((0.004, 0.0, 0.005)),
        p_pinch + Vector((0.0, 0.004, 0.003)),
        p_pinch + Vector((0.0, 0.004, -0.004)),
        lerp_vec(p_pinch, p_thm_l, 0.5) + Vector((-0.004, 0.0, -0.004)),
        p_thm_l,
        lerp_vec(p_thm_l, p_idx_l, 0.5) + Vector((0.0, -0.004, 0.0)),
    ]
    _add_tube_along_points(bm, loop_pts, radius=GOMA_BAND_RAD, segs=10, mat_idx=0, closed=True)
    # Second twisted lime/gold twin goma strand bundled right beside it!
    loop_pts2 = [p + Vector((0.0035, 0.0, 0.0035)) for p in loop_pts]
    _add_tube_along_points(bm, loop_pts2, radius=GOMA_BAND_RAD * 0.85, segs=8, mat_idx=1, closed=True)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(band_obj.data)
    bm.free()
    band_obj.data.update()


def place_trumpo_and_snapback_string(trumpo_root, string_obj, arm):
    """
    Place spinning wooden Trumpo squarely on the asphalt (`Z=0.000m`) ahead of Tere AND build the taut
    cotton tyate string + flattened red tansan bottle cap connecting her snapping right fist straight to the top!
    """
    pb_r = arm.pose.bones["hand_r"]
    mr = arm.matrix_world @ pb_r.matrix
    fist_p = mr.translation + mr.to_3x3().col[1].normalized() * 0.028

    # Spinning Trumpo landing cleanly on asphalt ahead-right of Tere (unobstructed taut string diagonal!)
    trumpo_pos = Vector((-0.215, -0.580, 0.0))
    trumpo_root.location = trumpo_pos
    trumpo_root.rotation_euler = Euler((deg(6.0), deg(-4.0), deg(24.0)), 'XYZ')

    # Dramatic unspooling spiraling cotton tyate string curling off the spinning Trumpo's waist up to Tere's tansan fist!
    p_top_attach = trumpo_pos + Vector((0.0, 0.008, 0.056))
    bm = bmesh.new()
    s_pts = []
    # 1.25 dynamic unspooling coils peeling off the spinning Trumpo waist!
    n_coil = 16
    for i in range(n_coil):
        u = i / float(n_coil - 1)
        th = -0.35 + u * 1.25 * 2.0 * math.pi
        rad = lerp(0.038, 0.054, u * u)
        zz = lerp(0.044, 0.072, u)
        s_pts.append(trumpo_pos + Vector((math.cos(th) * rad, math.sin(th) * rad, zz)))
    # Smooth taut whipping cord shooting straight up from peeling coil to Tere's snapping right fist!
    p_peel = s_pts[-1]
    n_whip = 18
    for i in range(1, n_whip):
        t = i / float(n_whip - 1)
        p = lerp_vec(p_peel, fist_p, t)
        whip = math.sin(t * math.pi) * 0.024 * math.sin(t * 2.5 * math.pi)
        p.x += whip
        p.z += math.sin(t * math.pi) * 0.016
        s_pts.append(p)
    _add_tube_along_points(bm, s_pts, radius=2.5 * MM, segs=8, mat_idx=0, closed=False)

    # Flattened Filipino red soda bottle cap (`tansan`) gripped cleanly at Tere's right fist!
    ret_cap = bmesh.ops.create_cone(
        bm, cap_ends=True, cap_tris=False, segments=16,
        radius1=TANSAN_RAD, radius2=TANSAN_RAD, depth=4.5 * MM,
        matrix=Matrix.Translation(fist_p + Vector((-0.012, 0.010, 0.004))) @ Euler((deg(45.0), deg(20.0), 0.0), 'XYZ').to_matrix().to_4x4(),
    )
    for v in ret_cap["verts"]:
        for f in v.link_faces:
            f.smooth = True
            f.material_index = 1

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(string_obj.data)
    bm.free()
    string_obj.data.update()


def update_kwak_tether_wrap(tether_obj, wit_arm):
    """Wrap vibrant snug Dr. Kwak-Kwak tie-dye knot ropes tightly around the witness's crossed bound wrists!"""
    pl = wit_arm.matrix_world @ wit_arm.pose.bones["hand_l"].head
    pr = wit_arm.matrix_world @ wit_arm.pose.bones["hand_r"].head
    mid = lerp_vec(pl, pr, 0.5) + Vector((0.0, -0.012, 0.006))

    bm = bmesh.new()
    # 3 snug criss-crossing tie-dye cord wraps binding both wrists tightly!
    for k, (ang_x, ang_y, m_idx) in enumerate(((16.0, -24.0, 0), (-18.0, 26.0, 1), (42.0, 6.0, 2))):
        rot = Euler((deg(ang_x), deg(ang_y), deg(k * 25.0)), 'XYZ').to_matrix()
        pts = []
        for i in range(28):
            a = 2.0 * math.pi * i / 28
            local_p = Vector((0.048 * math.cos(a), 0.036 * math.sin(a), 0.028 * math.sin(a)))
            pts.append(mid + rot @ local_p)
        _add_tube_along_points(bm, pts, radius=7.4 * MM, segs=8, mat_idx=m_idx, closed=True)

    # Chunky central tie-dye knot hub right at the crossed-wrist cinch!
    ret_kn = bmesh.ops.create_uvsphere(
        bm, u_segments=12, v_segments=8, radius=18.0 * MM,
        matrix=Matrix.Translation(mid + Vector((0.0, -0.024, 0.0))),
    )
    for v in ret_kn["verts"]:
        for f in v.link_faces:
            f.smooth = True
            f.material_index = 2

    # Trailing taut tie-dye tether cord pulling visibly forward-right!
    tail_pts = []
    for i in range(14):
        t = i / 13.0
        p = mid + Vector((-0.38 * t, -0.24 * t, -0.16 * t + 0.03 * math.sin(t * 2.0 * math.pi)))
        tail_pts.append(p)
    _add_tube_along_points(bm, tail_pts, radius=6.2 * MM, segs=8, mat_idx=0, closed=False)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(tether_obj.data)
    bm.free()
    tether_obj.data.update()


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
    """Overlay crisp dark header banner + bold white label text + Tere's tie-dye magenta-teal accent strip."""
    h, w, _ = img_rgba.shape
    bar_h = 38
    bg = np.array([0.07, 0.09, 0.14, 1.0], dtype=np.float32)
    img_rgba[h - bar_h:h, :, :3] = img_rgba[h - bar_h:h, :, :3] * 0.22 + bg[:3] * 0.78
    img_rgba[h - bar_h:h, :, 3] = 1.0
    # Signature Tere tie-dye magenta -> sunny gold -> turquoise gradient accent border!
    t = np.linspace(0.0, 1.0, w, dtype=np.float32)
    r_col = np.clip(0.95 * (1.0 - t) + 0.12 * t, 0.0, 1.0)
    g_col = np.clip(0.24 * (1.0 - t) + 0.86 * t, 0.0, 1.0)
    b_col = np.clip(0.66 * (1.0 - t) + 0.88 * t, 0.0, 1.0)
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


def render_qa_contact_sheet(tere_arm, tere_mesh, props_dict, out_png=QA_BRAIN_PNG):
    """Render sunlit 2x3 EEVEE QA contact sheet covering all 6 required hero & target frames."""
    col_stage = get_or_create_collection("COL_Stage_Lighting")
    col_wit   = get_or_create_collection("COL_Witness_Temp")

    # Append 3 distinct Youngstar witnesses for Panels 4, 5, 6!
    wit1_arm, wit1_mesh, wit1_objs = append_witness_kid("C09_Manoy",  MANOY_BLEND,  WITNESS_STAGE_X_1, col_wit)
    wit2_arm, wit2_mesh, wit2_objs = append_witness_kid("C05_Oriang", ORIANG_BLEND, WITNESS_STAGE_X_2, col_wit)
    wit3_arm, wit3_mesh, wit3_objs = append_witness_kid("C06_Paeng",  PAENG_BLEND,  WITNESS_STAGE_X_3, col_wit)
    all_wit_objs = wit1_objs + wit2_objs + wit3_objs

    # Bake temporary target actions onto each witness cleanly!
    tmp_acts = []
    for tag, w_arm, w_mesh, n_f, fn in (
        ("_TMP_WIT_KWAK",   wit1_arm, wit1_mesh, 32, eval_target_kwak_tethered),
        ("_TMP_WIT_SLEEP",  wit2_arm, wit2_mesh, 40, eval_target_goma_sleep),
        ("_TMP_WIT_DIZZY",  wit3_arm, wit3_mesh, 36, eval_target_trumpo_dizzy),
    ):
        wb = sorted(b.name for b in w_arm.data.bones)
        act = bake_canonical_action(w_arm, w_mesh, tag, n_f, fn, wb)
        w_arm.animation_data.action = act
        tmp_acts.extend([tag, f"SK_{tag}"])

    cam_data = bpy.data.cameras.new("CAM_Tere_QA")
    cam_data.lens = 50.0
    cam_obj = bpy.data.objects.new("CAM_Tere_QA", cam_data)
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

    kwak_orb   = props_dict["kwak_orb"]
    goma_band  = props_dict["goma_band"]
    trumpo_top = props_dict["trumpo"]
    trumpo_str = props_dict["trumpo_string"]
    kwak_teth  = props_dict["kwak_tether"]
    sleep_zzz  = props_dict["sleep_zzz"]
    dizzy_halo = props_dict["dizzy_halo"]
    slingshot_root = bpy.data.objects.get("SOCKET_Slingshot_L")

    # 6 required QA panels: (label, action_name, frame, cam_loc, cam_tgt, mode)
    panels = [
        ("1. Kwak HoldLoop (f12)",            "AN_C10_Tere_Kwak_HoldLoop",        12, ( 0.88, -1.86, 0.72), (-0.02, -0.06, 0.50), "kwak_hold"),
        ("2. Goma Pitikan Aim Hold (f12)",    "AN_C10_Tere_Goma_HoldLoop",        12, (-1.18, -1.56, 0.78), (-0.02, -0.14, 0.56), "goma_hold"),
        ("3. Trumpo Whip+Pullback Cast (f14)","AN_C10_Tere_Trumpo_SpinCast",      14, (-1.78, -1.66, 0.74), (-0.04, -0.24, 0.44), "trumpo_cast"),
        ("4. Target Kwak Tethered (f10)",     "AN_C10_Tere_Target_Kwak_Tethered", 10,
         (WITNESS_STAGE_X_1 + 0.96, -1.86, 0.72), (WITNESS_STAGE_X_1 - 0.02, -0.04, 0.48), "target_kwak"),
        ("5. Target Goma Sleep (f14)",        "AN_C10_Tere_Target_Goma_Sleep",    14,
         (WITNESS_STAGE_X_2 + 0.92, -1.82, 0.74), (WITNESS_STAGE_X_2 + 0.02, -0.04, 0.50), "target_sleep"),
        ("6. Target Trumpo Dizzy (f12)",      "AN_C10_Tere_Target_Trumpo_Dizzy",  12,
         (WITNESS_STAGE_X_3 + 0.96, -1.94, 0.76), (WITNESS_STAGE_X_3 + 0.02, -0.04, 0.52), "target_dizzy"),
    ]

    tmp_dir = tempfile.mkdtemp(prefix="tere_qa_")
    rendered_arrays = []

    lod_hide = (
        "C10_Tere_LOD1", "C10_Tere_LOD2",
        "SM_WaistRope_C10_Tere_LOD1", "SM_WaistRope_C10_Tere_LOD2",
        "SM_Prop_AmmoPouch_LOD1", "SM_Prop_AmmoPouch_LOD2",
        "SM_Prop_Slingshot_LOD0", "SM_Prop_Slingshot_LOD1", "SM_Prop_Slingshot_LOD2",
    )

    for idx, (label, act_name, frame, cam_loc, cam_tgt, mode) in enumerate(panels):
        for p_obj in (kwak_orb, goma_band, trumpo_top, trumpo_str, kwak_teth, sleep_zzz, dizzy_halo):
            set_hierarchy_visible(p_obj, False)
        for o in all_wit_objs:
            o.hide_viewport = True
            o.hide_render = True

        is_hero = mode in ("kwak_hold", "goma_hold", "trumpo_cast")
        set_hierarchy_visible(tere_arm, is_hero)
        if slingshot_root is not None:
            set_hierarchy_visible(slingshot_root, False)
        for lod_n in lod_hide:
            ob_l = bpy.data.objects.get(lod_n)
            if ob_l:
                ob_l.hide_viewport = True
                ob_l.hide_render = True

        if is_hero:
            tere_arm.animation_data.action = bpy.data.actions[act_name]
            sk_act = bpy.data.actions.get(f"SK_{act_name}")
            if sk_act and tere_mesh.data.shape_keys and tere_mesh.data.shape_keys.animation_data:
                tere_mesh.data.shape_keys.animation_data.action = sk_act
            sc.frame_set(frame)
            bpy.context.view_layer.update()

            if mode == "kwak_hold":
                place_kwak_orb_in_hand(kwak_orb, tere_arm)
                set_hierarchy_visible(kwak_orb, True)
            elif mode == "goma_hold":
                update_goma_rubber_band(goma_band, tere_arm)
                set_hierarchy_visible(goma_band, True)
            elif mode == "trumpo_cast":
                place_trumpo_and_snapback_string(trumpo_top, trumpo_str, tere_arm)
                set_hierarchy_visible(trumpo_top, True)
                set_hierarchy_visible(trumpo_str, True)

        elif mode == "target_kwak":
            for o in wit1_objs:
                o.hide_viewport = False; o.hide_render = False
            wit1_arm.animation_data.action = bpy.data.actions["_TMP_WIT_KWAK"]
            sk_w = bpy.data.actions.get("SK__TMP_WIT_KWAK")
            if sk_w and wit1_mesh.data.shape_keys and wit1_mesh.data.shape_keys.animation_data:
                wit1_mesh.data.shape_keys.animation_data.action = sk_w
            sc.frame_set(frame)
            bpy.context.view_layer.update()
            update_kwak_tether_wrap(kwak_teth, wit1_arm)
            set_hierarchy_visible(kwak_teth, True)

        elif mode == "target_sleep":
            for o in wit2_objs:
                o.hide_viewport = False; o.hide_render = False
            wit2_arm.animation_data.action = bpy.data.actions["_TMP_WIT_SLEEP"]
            sk_w = bpy.data.actions.get("SK__TMP_WIT_SLEEP")
            if sk_w and wit2_mesh.data.shape_keys and wit2_mesh.data.shape_keys.animation_data:
                wit2_mesh.data.shape_keys.animation_data.action = sk_w
            sc.frame_set(frame)
            bpy.context.view_layer.update()
            hd_w = wit2_arm.matrix_world @ wit2_arm.pose.bones["head"].head
            sleep_zzz.location = hd_w + Vector((0.112, -0.02, 0.062))
            sleep_zzz.rotation_euler = Euler((0.0, 0.0, deg(-24.0)), 'XYZ')
            set_hierarchy_visible(sleep_zzz, True)

        elif mode == "target_dizzy":
            for o in wit3_objs:
                o.hide_viewport = False; o.hide_render = False
            wit3_arm.animation_data.action = bpy.data.actions["_TMP_WIT_DIZZY"]
            sk_w = bpy.data.actions.get("SK__TMP_WIT_DIZZY")
            if sk_w and wit3_mesh.data.shape_keys and wit3_mesh.data.shape_keys.animation_data:
                wit3_mesh.data.shape_keys.animation_data.action = sk_w
            sc.frame_set(frame)
            bpy.context.view_layer.update()
            hd_w = wit3_arm.matrix_world @ wit3_arm.pose.bones["head"].head
            dizzy_halo.location = hd_w + Vector((0.0, 0.0, 0.252))
            dizzy_halo.rotation_euler = Euler((deg(10.0), deg(-8.0), deg(18.0)), 'XYZ')
            set_hierarchy_visible(dizzy_halo, True)
            # Spinning Trumpo whirling cleanly near Paeng's wobbly feet!
            trumpo_top.location = Vector((WITNESS_STAGE_X_3 - 0.32, -0.26, 0.0))
            trumpo_top.rotation_euler = Euler((deg(5.0), deg(4.0), deg(35.0)), 'XYZ')
            set_hierarchy_visible(trumpo_top, True)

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

    # Restore Tere visibility cleanly
    set_hierarchy_visible(tere_arm, True)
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
    im_s = bpy.data.images.new("Tere_QA_Sheet", cols * pw, rows * ph, alpha=True)
    im_s.pixels.foreach_set(sheet.ravel())
    im_s.filepath_raw = out_png
    im_s.file_format = 'PNG'
    im_s.save()
    bpy.data.images.remove(im_s)
    if os.path.abspath(out_png) != os.path.abspath(QA_LOCAL_PNG):
        os.makedirs(os.path.dirname(QA_LOCAL_PNG), exist_ok=True)
        shutil.copy2(out_png, QA_LOCAL_PNG)
    print(f"[QA SHEET] Rendered 2x3 sunlit EEVEE contact sheet -> {out_png} ({cols*pw}x{rows*ph})")

    # Clean up temporary witness objects & actions so C10_Tere_AllSkills_Animations.blend stays 100% pure Tere!
    for act_rm in tmp_acts:
        a = bpy.data.actions.get(act_rm)
        if a:
            bpy.data.actions.remove(a)
    for o in all_wit_objs:
        if o.name in bpy.data.objects:
            bpy.data.objects.remove(o, do_unlink=True)
    if col_wit.name in bpy.data.collections:
        bpy.data.collections.remove(col_wit)
    bpy.data.objects.remove(cam_obj, do_unlink=True)
    bpy.data.cameras.remove(cam_data)
    return out_png


def cross_check_shared_target_rigs():
    """Verify ALL 3 shared target clips across extreme body, skirt & long-hair rigs (12-kid portability!)."""
    print("\n--- Cross-Checking ALL 3 Shared Target Clips Across 6 Youngstar Rigs (Jopay, Oriang, Kikay, Tere, Paeng, Manoy) ---")
    test_rigs = [
        ("C04_Jopay",  JOPAY_BLEND),   # Shortest legs & arms (armL=0.227m, wide hair)
        ("C05_Oriang", ORIANG_BLEND),  # Tallest legs + 25-bone 3-seg skirt + hip bag
        ("C07_Kikay",  KIKAY_BLEND),   # 98-bone 2-seg pleated skirt + tallest shoulders
        ("C10_Tere",   TERE_BLEND),    # 102-bone long hair (21 hair bones) + pouch
        ("C06_Paeng",  PAENG_BLEND),   # 81 canonical bones (witness Panel 6)
        ("C09_Manoy",  MANOY_BLEND),   # 81 canonical bones (witness Panel 4)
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


def build_all_tere_props(col_props):
    mat_goma_pink = make_principled_mat("MAT_Goma_NeonPink", (0.98, 0.10, 0.48), roughness=0.36, emission_color=(0.98, 0.12, 0.50), emission_strength=0.22)
    mat_goma_gold = make_principled_mat("MAT_Goma_LimeGold", (0.98, 0.82, 0.08), roughness=0.36, emission_color=(0.98, 0.82, 0.10), emission_strength=0.18)
    mat_tyate     = make_principled_mat("MAT_Trumpo_Tyate",  (0.95, 0.92, 0.84), roughness=0.72)
    mat_tansan    = make_principled_mat("MAT_Trumpo_Tansan", (0.90, 0.14, 0.16), roughness=0.22, metallic=0.68, coat=0.60)
    mat_mag       = make_principled_mat("MAT_Kwak_Magenta",  (0.96, 0.08, 0.52), roughness=0.30, coat=0.40, emission_color=(0.96, 0.10, 0.54), emission_strength=0.26)
    mat_teal      = make_principled_mat("MAT_Kwak_Teal",     (0.04, 0.78, 0.88), roughness=0.30, coat=0.40, emission_color=(0.04, 0.80, 0.90), emission_strength=0.26)
    mat_gold      = make_principled_mat("MAT_Kwak_SunGold",  (0.99, 0.68, 0.04), roughness=0.28, coat=0.40, emission_color=(0.99, 0.72, 0.06), emission_strength=0.24)

    zzz_root, dizzy_root = build_sleep_and_dizzy_props(col_props)
    return {
        "kwak_orb":      build_kwak_knot_orb(col_props),
        "goma_band":     build_dynamic_mesh_prop("SM_Prop_Goma_Band", col_props, [mat_goma_pink, mat_goma_gold]),
        "trumpo":        build_trumpo_prop(col_props),
        "trumpo_string": build_dynamic_mesh_prop("SM_Prop_Trumpo_String", col_props, [mat_tyate, mat_tansan]),
        "kwak_tether":   build_dynamic_mesh_prop("SM_Prop_Kwak_Tether", col_props, [mat_mag, mat_teal, mat_gold]),
        "sleep_zzz":     zzz_root,
        "dizzy_halo":    dizzy_root,
    }


def run(render_qa=True, out_qa_png=QA_BRAIN_PNG):
    print("\n===============================================================================")
    print("  C10_TERE (CONTROLLER — KWAK / GOMA PITIKAN / TRUMPO) 12-CLIP SUITE")
    print("===============================================================================")

    # 1. Cross-check ALL 3 shared target clips across 6 Youngstar rigs FIRST
    portability_reports = cross_check_shared_target_rigs()

    # 2. Open C10_Tere.blend cleanly
    bpy.ops.wm.open_mainfile(filepath=TERE_BLEND)
    bpy.context.scene.render.fps = FPS
    bpy.context.scene.render.fps_base = 1.0

    tere_arm  = bpy.data.objects["C10_Tere_Armature"]
    tere_mesh = bpy.data.objects["C10_Tere_LOD0"]
    tere_bones = sorted(b.name for b in tere_arm.data.bones)
    print(f"\n[RIG] C10_Tere_Armature loaded: {len(tere_bones)} bones (81 canonical + 21 long-hair)")
    assert len(tere_bones) == 102, f"Expected 102 bones on C10_Tere_Armature, got {len(tere_bones)}"

    # Hide LOD1/LOD2 + slingshot copies from showcase viewport clutter
    for lod_name in (
        "C10_Tere_LOD1", "C10_Tere_LOD2",
        "SM_WaistRope_C10_Tere_LOD1", "SM_WaistRope_C10_Tere_LOD2",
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

    col_props = get_or_create_collection("COL_Props_Tere")
    props_dict = build_all_tere_props(col_props)
    setup_studio_stage_and_lighting()

    # 3. Bake & audit all 9 Tere Hero Clips + 3 Shared Target Clips onto C10_Tere_Armature (102 bones!)
    print("\n--- Baking & Auditing 9 C10_Tere Hero Clips + 3 Shared Target Clips (102 bones) ---")
    qa_reports = []
    for name, n_frames, fn, is_loop, grounded in TERE_CLIPS + TARGET_CLIPS:
        bake_canonical_action(tere_arm, tere_mesh, name, n_frames, fn, tere_bones)
        qa_reports.append(audit_action(tere_arm, tere_mesh, name, n_frames, is_loop, grounded, tere_bones, fn))

    # 4. Render 2x3 sunlit EEVEE QA contact sheet
    qa_png = None
    if render_qa:
        qa_png = render_qa_contact_sheet(tere_arm, tere_mesh, props_dict, out_png=out_qa_png)

    # 5. Leave saved showcase blend cleanly posed at Goma_HoldLoop frame 12 (iconic Filipino Goma Pitikan aim!)
    tere_arm.animation_data.action = bpy.data.actions["AN_C10_Tere_Goma_HoldLoop"]
    bpy.context.scene.frame_start = 1
    bpy.context.scene.frame_end = 48
    bpy.context.scene.frame_set(12)
    bpy.context.view_layer.update()

    for p_obj in props_dict.values():
        set_hierarchy_visible(p_obj, False)
    update_goma_rubber_band(props_dict["goma_band"], tere_arm)
    set_hierarchy_visible(props_dict["goma_band"], True)

    os.makedirs(os.path.dirname(OUT_BLEND), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
    print(f"\n[SUCCESS] Saved {OUT_BLEND} with ALL 12 clips (0 .scale fcurves, ALL QA PASSED)!")
    return {
        "blend": OUT_BLEND,
        "qa_png": qa_png,
        "clips": len(qa_reports),
        "qa": qa_reports,
        "portability": portability_reports,
    }


def render_from_saved_blend(blend_path=OUT_BLEND, out_qa_png=QA_BRAIN_PNG):
    """Open already-baked C10_Tere_AllSkills_Animations.blend and render only the 2x3 sunlit EEVEE QA sheet."""
    bpy.ops.wm.open_mainfile(filepath=blend_path)
    tere_arm  = bpy.data.objects["C10_Tere_Armature"]
    tere_mesh = bpy.data.objects["C10_Tere_LOD0"]
    props_dict = {
        "kwak_orb":      bpy.data.objects["PROP_Kwak_Orb_Root"],
        "goma_band":     bpy.data.objects["SM_Prop_Goma_Band"],
        "trumpo":        bpy.data.objects["PROP_Trumpo_Root"],
        "trumpo_string": bpy.data.objects["SM_Prop_Trumpo_String"],
        "kwak_tether":   bpy.data.objects["SM_Prop_Kwak_Tether"],
        "sleep_zzz":     bpy.data.objects["PROP_Sleep_Zzz_Root"],
        "dizzy_halo":    bpy.data.objects["PROP_Dizzy_Halo_Root"],
    }
    return render_qa_contact_sheet(tere_arm, tere_mesh, props_dict, out_png=out_qa_png)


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
