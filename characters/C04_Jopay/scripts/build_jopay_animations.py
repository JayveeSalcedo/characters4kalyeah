"""
Hero #2: C04_Jopay (Defender — Sili-Tubig) — Complete 11-Clip Game-Ready Animation Suite
Blender 5.3.0 | 30 fps | Canonical Rig Engine | ZERO .scale fcurves | Rest-Roll-Agnostic Auto-IK

Clips baked onto C04_Jopay_Armature (saved in C04_Jopay_Skills_Showcase.blend):
  Skill 1 — Water Rescue (Kneel & pour cool tubig to revive a downed squadmate):
    1. AN_C04_Jopay_WaterRescue_KneelStart   (1..20)  : Drops onto right knee, left foot planted sturdy, presents tabo
    2. AN_C04_Jopay_WaterRescue_ChannelLoop  (1..36)  : Seamless warm pouring/splashing rhythm + encouraging left hand
    3. AN_C04_Jopay_WaterRescue_FinishRise   (1..24)  : Joyful spring back to standing with upbeat fist-cheer
  Skill 2 — Water Splash (360-deg joyful tabo splash wave):
    4. AN_C04_Jopay_WaterSplash_Equip        (1..18)  : Sweeps bright tabo up eagerly in right hand
    5. AN_C04_Jopay_WaterSplash_HoldLoop     (1..36)  : Seamless bouncy tabo-cradle ready stance (UpperBody Layer 1 safe)
    6. AN_C04_Jopay_WaterSplash_Cast         (1..28)  : Big joyful 360-deg overhead-to-horizontal tabo splash wave
  Skill 3 — Pepper Tag (Mischievous Sili Labuyo freeze-tag poke):
    7. AN_C04_Jopay_PepperTag_Equip          (1..18)  : Lifts fiery sili labuyo mischievously up near right shoulder
    8. AN_C04_Jopay_PepperTag_HoldLoop       (1..36)  : Seamless cheeky taya pounce-ready hold waggling sili (Layer 1 safe)
    9. AN_C04_Jopay_PepperTag_LungeTag       (1..24)  : Explosive forward lunge shoulder-poke ("SILI!") + recoil hop back

Shared Target Clips (81 canonical bones, baked on C03_Inggo_Armature, proportion-adaptive across ALL 12 Youngstars!):
   10. AN_Shared_Target_Sili_Frozen          (1..30)  : Seamless comical Sili-Tubig mid-stride statue + spicy shiver
   11. AN_Shared_Target_Sili_ReviveRise      (1..32)  : Splashed awake from downed kneel, shaking water off arms -> ready

Exporter API:
  Exposes `bake_canonical_action`, `eval_shared_sili_frozen`, `eval_shared_sili_revive_rise`,
  `JOPAY_CLIPS`, `TARGET_CLIPS`, `apply_kid_pose` so Unity exporters can bake natively onto ALL 12 Youngstars.

Blender 5.3 APIs used:
  - action.layers / strip.channelbags (slotted actions in Blender 5.x)
  - scene.render.engine = 'BLENDER_EEVEE'
  - bpy.data.meshes / bmesh / mathutils
"""

import math
import os
import bpy
import bmesh
from mathutils import Vector, Euler, Quaternion, Matrix

MM = 0.001
FPS = 30

JOPAY_BLEND   = "/Users/virgiliosalcedo/Desktop/KALYEAH-PREP/final characters/C04_Jopay/C04_Jopay.blend"
INGGO_BLEND   = "/Users/virgiliosalcedo/Desktop/KALYEAH-PREP/final characters/C03_Inggo/C03_Inggo.blend"
OUT_BLEND     = "/Users/virgiliosalcedo/Desktop/KALYEAH-PREP/final characters/C04_Jopay/C04_Jopay_Skills_Showcase.blend"

INGGO_STAGE_X = 2.40   # Witness target C03_Inggo X position in showcase blend

# Reference rig proportions (C03_Inggo) used for proportion-adaptive shared target clips across all 12 kids
REF_PEL_Z     = 0.4666
REF_SH_Z      = 0.6735
REF_FT_Z      = 0.0566
REF_USABLE_LG = REF_PEL_Z - REF_FT_Z   # 0.4100 m
REF_ARM_LEN   = 0.2463

# Calibrated grip constants (1 Blender unit = 1 metre)
PALM_GRIP_OFFSET = 0.042
TABO_CUP_RADIUS_BOT = 0.056
TABO_CUP_RADIUS_TOP = 0.072
TABO_CUP_HEIGHT     = 0.124
TABO_WALL_THICK     = 4.5 * MM
SILI_POD_LEN        = 0.105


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


def ease_out_back(t, s=1.35):
    t = clamp(t) - 1.0
    return 1.0 + t * t * ((s + 1.0) * t + s)


def deg(d):
    return math.radians(d)


# ---------------------------------------------------------------------------
# Rest-Roll-Agnostic Auto-Axis Rigging Helpers (Zero Twist across ALL 12 Kids!)
# Reused directly from proven C03_Inggo engine + ball-toe grounder & Jopay bag sway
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


def set_clavicle_world_rot(arm, side, lift_deg=0.0, protract_deg=0.0):
    """Rest-roll-agnostic clavicle lift & forward protraction (handles Jopay's flipped clavicle_r cleanly!)."""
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


def orient_hand_zero_twist(arm, pb_forearm, pb_hand, aim_w, palm_dir_w=None, side='l', max_twist_deg=64.0):
    """Zero-twist anatomical hand orientation with forearm twist sharing (strictly <= 64 deg wrist twist)."""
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
    # Slight 6mm cushion below full extension prevents knee/elbow snapping to 180 deg!
    d = max(abs(l1 - l2) + 0.008, min(l1 + l2 - 0.006, to_t.length))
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


def pose_fingers(arm, side, curl=0.45, spread=0.25, grip_style='default'):
    sign = -1.0 if side == 'l' else 1.0
    if grip_style == 'pinch':
        per_finger = [0.46, 0.50, 0.78, 0.85]
        splay_mult = 0.20
    elif grip_style == 'poke':
        # Playful "SILI!" tagger poke: index + thumb pinching sili forward, outer 3 curled tight!
        per_finger = [0.22, 0.88, 0.92, 0.94]
        splay_mult = 0.14
    elif grip_style == 'bar':
        # Firm tabo handle grip / cheering fist
        per_finger = [0.90, 0.95, 0.95, 0.90]
        splay_mult = 0.08
    elif grip_style == 'open':
        per_finger = [0.05, 0.07, 0.10, 0.12]
        splay_mult = 0.94
    else:
        per_finger = [curl, curl * 1.04, curl * 1.08, curl * 1.02]
        splay_mult = spread

    for fidx, fname in enumerate(["index", "middle", "ring", "pinky"]):
        c = per_finger[fidx]
        base = 8.0 + c * 70.0
        splay = (fidx - 1.5) * 7.0 * splay_mult * (-sign)
        for seg, mult in [("01", 0.92), ("02", 1.12), ("03", 0.86)]:
            pb = arm.pose.bones.get(f"{fname}_{seg}_{side}")
            if pb:
                set_bone_rot_local(pb, rx_deg=sign * base * mult, ry_deg=0.0, rz_deg=splay if seg == "01" else 0.0)

    if grip_style == 'pinch':
        thumb_spec = [("01", sign * 32.0, -sign * 22.0), ("02", sign * 24.0, 0.0), ("03", sign * 16.0, 0.0)]
    elif grip_style == 'poke':
        thumb_spec = [("01", sign * 28.0, -sign * 24.0), ("02", sign * 22.0, 0.0), ("03", sign * 14.0, 0.0)]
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


def apply_kid_pose(
    arm, mesh,
    pelvis_dx=0.0, pelvis_dy=0.0, pelvis_dz=0.0,
    pelvis_pitch=0.0, pelvis_roll=0.0, pelvis_yaw=0.0,
    spine_pitch=0.0, spine_roll=0.0, spine_yaw=0.0,
    head_pitch=0.0, head_roll=0.0, head_yaw=0.0,
    clav_lift_l=0.0, clav_lift_r=0.0,
    clav_fwd_l=0.0, clav_fwd_r=0.0,
    foot_l_xy=( 0.115,  0.00), foot_r_xy=(-0.115,  0.00),
    foot_l_z=0.0, foot_r_z=0.0,
    foot_l_pitch=0.0, foot_r_pitch=0.0,
    foot_l_yaw=0.0, foot_r_yaw=0.0,
    ball_l_flat=False, ball_r_flat=False,
    knee_l_bias=Vector(( 0.14, -0.38, -0.14)),
    knee_r_bias=Vector((-0.14, -0.38, -0.14)),
    hand_l_tgt=Vector(( 0.21, -0.12, 0.50)),
    hand_r_tgt=Vector((-0.21, -0.12, 0.50)),
    elbow_l_off=Vector(( 0.22,  0.22, -0.14)),
    elbow_r_off=Vector((-0.22,  0.22, -0.14)),
    hand_aim_l=Vector(( 0.18, -0.82, -0.35)),
    hand_aim_r=Vector((-0.18, -0.82, -0.35)),
    palm_l=None, palm_r=None,
    hand_curl_l=0.45, hand_curl_r=0.45,
    hand_spread_l=0.25, hand_spread_r=0.25,
    grip_l='default', grip_r='default',
    blink_l=0.0, blink_r=0.0,
    bag_out_deg=0.0, bag_back_deg=0.0,
    proportional=False,
    tabo_tilt_deg=0.0,
):
    """
    Rest-origin-normalized, rest-roll-agnostic pose applier for ALL 12 KALYEAH kids!
    When `proportional=True` (used by shared target clips), automatically scales pelvis vertical
    drop and hand Z heights relative to the target kid's actual leg & shoulder dimensions so
    kneeling, standing, and outstretched arms stay grounded and anatomical across all 12 rigs.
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
        # Keep stance stride proportional to leg length so short-legged kids never overstretch!
        stride_scale = lerp(1.0, leg_ratio, 0.70)
        eff_fl_xy = (foot_l_xy[0], foot_l_xy[1] * stride_scale)
        eff_fr_xy = (foot_r_xy[0], foot_r_xy[1] * stride_scale)
        # Keep hands at exact anatomical shoulder-relative height across tall & short kids!
        hand_z_shift = (sh_rest_z - REF_SH_Z) + (eff_pelvis_dz - pelvis_dz)
        actual_arm = (bones["lowerarm_l"].head_local - bones["upperarm_l"].head_local).length + \
                     (bones["hand_l"].head_local - bones["lowerarm_l"].head_local).length
        hand_xy_scale = clamp(actual_arm / REF_ARM_LEN, 0.88, 1.12)

    set_bone_world_offset(arm, "pelvis", Vector((pelvis_dx, pelvis_dy, eff_pelvis_dz)))
    set_bone_rot_local(arm.pose.bones["pelvis"], rx_deg=pelvis_roll, ry_deg=pelvis_yaw, rz_deg=pelvis_pitch)
    for sname, w in [("spine_01", 0.16), ("spine_02", 0.18), ("spine_03", 0.22), ("spine_04", 0.22), ("spine_05", 0.22)]:
        set_bone_rot_local(arm.pose.bones[sname], rx_deg=spine_roll * w, ry_deg=spine_yaw * w, rz_deg=spine_pitch * w)
    set_bone_rot_local(arm.pose.bones["neck_01"], rx_deg=head_roll * 0.30, ry_deg=head_yaw * 0.30, rz_deg=head_pitch * 0.40)
    set_bone_rot_local(arm.pose.bones["neck_02"], rx_deg=head_roll * 0.30, ry_deg=head_yaw * 0.30, rz_deg=head_pitch * 0.30)
    set_bone_rot_local(arm.pose.bones["head"],    rx_deg=head_roll * 0.40, ry_deg=head_yaw * 0.40, rz_deg=head_pitch * 0.30)

    # Optional natural gravity/secondary sway on Jopay's side bag (safely ignored on rigs without bag bones)
    pb_b1 = arm.pose.bones.get("bag_01")
    pb_b2 = arm.pose.bones.get("bag_02")
    if pb_b1 is not None:
        set_bone_rot_local(pb_b1, rx_deg=bag_back_deg, ry_deg=0.0, rz_deg=bag_out_deg)
    if pb_b2 is not None:
        set_bone_rot_local(pb_b2, rx_deg=bag_back_deg * 0.45, ry_deg=0.0, rz_deg=bag_out_deg * 0.35)

    bpy.context.view_layer.update()
    set_clavicle_world_rot(arm, 'l', lift_deg=clav_lift_l, protract_deg=clav_fwd_l)
    set_clavicle_world_rot(arm, 'r', lift_deg=clav_lift_r, protract_deg=clav_fwd_r)
    bpy.context.view_layer.update()

    # Legs (auto-detected front-of-knee pole + exact flat-sole foot + optional kneeling flat toe-ball)
    pelvis_w = arm.matrix_world @ arm.pose.bones["pelvis"].head
    fl_tgt = Vector((eff_fl_xy[0], eff_fl_xy[1] + base_y, foot_rest_z + eff_foot_l_z))
    fr_tgt = Vector((eff_fr_xy[0], eff_fr_xy[1] + base_y, foot_rest_z + eff_foot_r_z))
    solve_2bone_ik_auto(arm, "thigh_l", "calf_l", "foot_l", fl_tgt, pelvis_w + knee_l_bias, Vector((0.0, -1.0, 0.0)))
    solve_2bone_ik_auto(arm, "thigh_r", "calf_r", "foot_r", fr_tgt, pelvis_w + knee_r_bias, Vector((0.0, -1.0, 0.0)))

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

    # Arms & Hands
    bpy.context.view_layer.update()
    sh_l = arm.matrix_world @ arm.pose.bones["upperarm_l"].head
    sh_r = arm.matrix_world @ arm.pose.bones["upperarm_r"].head

    hl = Vector((hand_l_tgt.x * hand_xy_scale, hand_l_tgt.y * hand_xy_scale + base_y, hand_l_tgt.z + hand_z_shift))
    hr = Vector((hand_r_tgt.x * hand_xy_scale, hand_r_tgt.y * hand_xy_scale + base_y, hand_r_tgt.z + hand_z_shift))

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
# BASE ATHLETIC GUARD POSES (Jopay Hero & Shared Target)
# ---------------------------------------------------------------------------
def eval_jopay_ready(u=0.0):
    w = u * 2.0 * math.pi
    b = math.sin(w)
    return dict(
        pelvis_dx=0.0, pelvis_dy=0.0, pelvis_dz=-0.022 + 0.008 * b,
        pelvis_pitch=-5.0, pelvis_roll=0.0, pelvis_yaw=6.0,
        spine_pitch=-4.0, spine_roll=0.0, spine_yaw=-6.0,
        head_pitch=7.0, head_roll=-2.0, head_yaw=2.0,
        clav_lift_l=4.0, clav_lift_r=4.0,
        clav_fwd_l=2.0, clav_fwd_r=2.0,
        foot_l_xy=( 0.118, -0.055), foot_r_xy=(-0.118,  0.050),
        foot_l_z=0.0, foot_r_z=0.0,
        foot_l_pitch=0.0, foot_r_pitch=0.0,
        foot_l_yaw=8.0, foot_r_yaw=-10.0,
        ball_l_flat=False, ball_r_flat=False,
        knee_l_bias=Vector(( 0.14, -0.38, -0.10)),
        knee_r_bias=Vector((-0.14, -0.38, -0.10)),
        hand_l_tgt=Vector(( 0.21, -0.11, 0.49 + 0.008 * b)),
        hand_r_tgt=Vector((-0.21, -0.11, 0.49 + 0.008 * b)),
        elbow_l_off=Vector(( 0.20, 0.22, -0.14)),
        elbow_r_off=Vector((-0.20, 0.22, -0.14)),
        hand_aim_l=Vector(( 0.10, -0.65, -0.75)),
        hand_aim_r=Vector((-0.10, -0.65, -0.75)),
        palm_l=Vector((-0.85, -0.25, -0.20)),
        palm_r=Vector(( 0.85, -0.25, -0.20)),
        hand_curl_l=0.40, hand_curl_r=0.40,
        bag_out_deg=4.0, bag_back_deg=2.0,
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
        hand_l_tgt=Vector(( 0.21, -0.12, 0.50 + 0.008 * b)),
        hand_r_tgt=Vector((-0.21, -0.10, 0.50 + 0.008 * b)),
        elbow_l_off=Vector(( 0.20, 0.22, -0.14)),
        elbow_r_off=Vector((-0.20, 0.22, -0.14)),
        hand_aim_l=Vector(( 0.10, -0.65, -0.75)),
        hand_aim_r=Vector((-0.10, -0.65, -0.75)),
        palm_l=Vector((-0.85, -0.25, -0.20)),
        palm_r=Vector(( 0.85, -0.25, -0.20)),
        hand_curl_l=0.42, hand_curl_r=0.42,
    )


# ===========================================================================
# SKILL 1 — WATER RESCUE (KneelStart, ChannelLoop, FinishRise)
# Warm-hearted squad protector kneeling on right knee, pouring cool tubig!
# ===========================================================================
def eval_s1_channel_loop(u):
    """
    2. AN_C04_Jopay_WaterRescue_ChannelLoop (1..36, seamless 0.000000m loop!):
    True grounded right-knee kneel with left foot planted flat & sturdy; warm rhythmic pouring &
    splashing motion with her tabo in right hand while left hand gestures encouragingly ("Tubig! Bangon!").
    """
    w = u * 2.0 * math.pi
    s1 = math.sin(w)
    c1 = math.cos(w)
    c2 = math.cos(2.0 * w)
    # Pour phase: 0 -> 1 -> 0 per loop as Jopay tilts her tabo warmly toward her fallen friend!
    pour = 0.5 - 0.5 * c1

    return dict(
        pelvis_dx=0.008 + 0.006 * s1,
        pelvis_dy=-0.015 - 0.010 * pour,
        pelvis_dz=-0.194 + 0.005 * c2,          # Exact textbook right-knee-on-ground kneel (calf_r Z~0.034m!)
        pelvis_pitch=-14.0 - 2.5 * pour,
        pelvis_roll=2.5 + 2.0 * s1,
        pelvis_yaw=10.0 - 4.0 * s1,
        spine_pitch=-16.0 - 5.0 * pour + 1.5 * c2,
        spine_roll=3.5 + 2.5 * s1,
        spine_yaw=-4.0 + 10.0 * pour,
        head_pitch=8.0 + 3.0 * pour + 2.5 * c2, # warm caring gaze angled directly down at fallen friend!
        head_roll=-5.0 + 4.5 * s1,
        head_yaw=-4.0 - 6.0 * pour,
        clav_lift_l=10.0 + 4.0 * math.sin(w + 0.8),
        clav_lift_r=14.0 + 5.0 * pour,
        clav_fwd_l=12.0 + 4.0 * s1,
        clav_fwd_r=16.0 + 6.0 * pour,
        # Sturdy planted left foot (Z=0.00 flat sole) + true grounded right knee w/ curled flat toes
        foot_l_xy=( 0.145, -0.185),
        foot_r_xy=(-0.095,  0.162),
        foot_l_z=0.0,
        foot_r_z=0.025,
        foot_l_pitch=0.0,
        foot_r_pitch=-40.0,
        foot_l_yaw=10.0,
        foot_r_yaw=-4.0,
        ball_l_flat=False,
        ball_r_flat=True,
        knee_l_bias=Vector(( 0.17, -0.42,  0.04)),
        knee_r_bias=Vector((-0.07, -0.34, -0.52)),
        # Left hand extended warmly forward-left & open encouraging ("Tubig! Bangon!"), clear of chest/bag!
        hand_l_tgt=Vector(( 0.245 + 0.016 * s1, -0.265 - 0.020 * c1, 0.425 + 0.035 * math.sin(w + 0.9))),
        elbow_l_off=Vector(( 0.26,  0.10, -0.06)),
        hand_aim_l=Vector(( 0.08 + 0.10 * s1, -0.84,  0.50 + 0.16 * math.sin(w + 0.9))),
        palm_l=Vector((-0.38, -0.36,  0.84)),
        hand_curl_l=0.10, hand_spread_l=0.82, grip_l='open',
        # Right hand holding tabo forward-right, lifting slightly & tilting rhythmically to pour cool water!
        hand_r_tgt=Vector((-0.165 + 0.024 * pour, -0.265 - 0.030 * pour, 0.420 + 0.028 * math.sin(w - 0.4) - 0.016 * pour)),
        elbow_r_off=Vector((-0.26,  0.10, -0.04)),
        hand_aim_r=Vector(( 0.20 + 0.18 * pour, -0.92,  0.16 - 0.34 * pour)),
        palm_r=Vector(( 0.80,  0.22, -0.38 - 0.25 * pour)),
        hand_curl_r=0.90, hand_spread_r=0.08, grip_r='bar',
        blink_l=0.0, blink_r=0.0,
        bag_out_deg=8.0 + 2.0 * s1, bag_back_deg=6.0,
        tabo_tilt_deg=18.0 + 34.0 * pour,
    )


def eval_s1_kneel_start(u):
    """1. AN_C04_Jopay_WaterRescue_KneelStart (1..20): Drops smoothly onto right knee, presenting tabo!"""
    ready = eval_jopay_ready(0.0)
    chan0 = eval_s1_channel_loop(0.0)

    if u < 0.38:
        t = smoothstep(u / 0.38)
        step_in = dict(
            pelvis_dx=0.005, pelvis_dy=-0.010, pelvis_dz=-0.072,
            pelvis_pitch=-10.0, pelvis_roll=2.0, pelvis_yaw=8.0,
            spine_pitch=-10.0, spine_roll=2.0, spine_yaw=-4.0,
            head_pitch=14.0, head_roll=-3.0, head_yaw=-2.0,
            clav_lift_l=8.0, clav_lift_r=10.0, clav_fwd_l=8.0, clav_fwd_r=10.0,
            foot_l_xy=( 0.145, -0.160), foot_r_xy=(-0.105,  0.145),
            foot_l_z=0.0, foot_r_z=0.026,
            foot_l_pitch=0.0, foot_r_pitch=-22.0,
            foot_l_yaw=10.0, foot_r_yaw=-6.0,
            ball_l_flat=False, ball_r_flat=True,
            knee_l_bias=Vector(( 0.16, -0.40, -0.04)),
            knee_r_bias=Vector((-0.10, -0.36, -0.26)),
            hand_l_tgt=Vector(( 0.22, -0.17, 0.52)),
            elbow_l_off=Vector(( 0.24, 0.14, -0.10)),
            hand_aim_l=Vector(( 0.0, -0.88, 0.18)),
            palm_l=Vector((-0.65, -0.35, 0.65)),
            hand_curl_l=0.22, hand_spread_l=0.55, grip_l='open',
            hand_r_tgt=Vector((-0.20, -0.19, 0.56)),
            elbow_r_off=Vector((-0.25, 0.14, -0.08)),
            hand_aim_r=Vector(( 0.12, -0.94, 0.22)),
            palm_r=Vector(( 0.88, 0.15, -0.25)),
            hand_curl_r=0.90, hand_spread_r=0.08, grip_r='bar',
            bag_out_deg=14.0, bag_back_deg=8.0,
        )
        return blend_pose_dicts(ready, step_in, t)
    else:
        t = ease_out_cubic((u - 0.38) / 0.62)
        step_in = eval_s1_kneel_start(0.379)
        return blend_pose_dicts(step_in, chan0, t)


def eval_s1_finish_rise(u):
    """3. AN_C04_Jopay_WaterRescue_FinishRise (1..24): Joyful spring back to standing with upbeat fist-cheer!"""
    chan0 = eval_s1_channel_loop(0.0)
    ready = eval_jopay_ready(0.0)

    if u < 0.22:
        t = smoothstep(u / 0.22)
        load = dict(chan0)
        load["pelvis_dz"] = -0.198
        load["pelvis_pitch"] = -18.0
        load["spine_pitch"] = -18.0
        load["head_pitch"] = 18.0
        load["hand_l_tgt"] = Vector(( 0.19, -0.20, 0.38))
        load["hand_r_tgt"] = Vector((-0.20, -0.20, 0.41))
        return blend_pose_dicts(chan0, load, t)

    elif u < 0.64:
        t = ease_out_back((u - 0.22) / 0.42, s=1.10)
        tc = clamp((u - 0.22) / 0.42)
        load = eval_s1_finish_rise(0.219)
        cheer = dict(
            pelvis_dx=-0.010, pelvis_dy=-0.015, pelvis_dz=-0.008,
            pelvis_pitch=4.0, pelvis_roll=-4.0, pelvis_yaw=-10.0,
            spine_pitch=8.0, spine_roll=-5.0, spine_yaw=-14.0,
            head_pitch=14.0, head_roll=8.0, head_yaw=14.0,
            clav_lift_l=32.0, clav_lift_r=18.0, clav_fwd_l=6.0, clav_fwd_r=8.0,
            foot_l_xy=( 0.130, -0.075), foot_r_xy=(-0.125,  0.055),
            foot_l_z=0.0, foot_r_z=0.0,
            foot_l_pitch=0.0, foot_r_pitch=0.0,
            foot_l_yaw=10.0, foot_r_yaw=-12.0,
            ball_l_flat=False, ball_r_flat=False,
            knee_l_bias=Vector(( 0.15, -0.38, -0.10)),
            knee_r_bias=Vector((-0.15, -0.38, -0.10)),
            # BIG UPBEAT JOYFUL FIST-CHEER HIGH WITH LEFT ARM!
            hand_l_tgt=Vector(( 0.235, -0.115, 0.835)),
            elbow_l_off=Vector(( 0.26,  0.08, -0.04)),
            hand_aim_l=Vector(( 0.30, -0.25,  0.92)),
            palm_l=Vector((-0.45, -0.82,  0.34)),
            hand_curl_l=0.94, hand_spread_l=0.06, grip_l='bar',
            # Right hand happily hoisting tabo outward-right!
            hand_r_tgt=Vector((-0.245, -0.155, 0.700)),
            elbow_r_off=Vector((-0.26,  0.14, -0.08)),
            hand_aim_r=Vector((-0.24, -0.88,  0.40)),
            palm_r=Vector(( 0.84, -0.22, -0.45)),
            hand_curl_r=0.90, hand_spread_r=0.08, grip_r='bar',
            bag_out_deg=12.0, bag_back_deg=4.0,
        )
        res = blend_pose_dicts(load, cheer, tc)
        # Smooth right-foot step-in clearance so toes never dip below floor during kneel-to-stand!
        if tc < 0.72:
            st = tc / 0.72
            res["foot_r_z"] = lerp(0.025, 0.0, st) + 0.045 * math.sin(st * math.pi)
            res["foot_r_pitch"] = lerp(-40.0, 0.0, st)
            res["ball_r_flat"] = st < 0.25
        else:
            res["foot_r_z"] = 0.0
            res["foot_r_pitch"] = 0.0
            res["ball_r_flat"] = False
        # Lively overshoot pop on cheering fist Z!
        res["hand_l_tgt"] = Vector((res["hand_l_tgt"].x, res["hand_l_tgt"].y, lerp(load["hand_l_tgt"].z, cheer["hand_l_tgt"].z, clamp(t, 0.0, 1.08))))
        return res

    else:
        t = smoothstep((u - 0.64) / 0.36)
        cheer = eval_s1_finish_rise(0.639)
        return blend_pose_dicts(cheer, ready, t)


# ===========================================================================
# SKILL 2 — WATER SPLASH (Equip, HoldLoop, Cast)
# Playful bouncy tabo-cradle (Layer 1 ready) -> BIG 360-deg Splash Wave!
# ===========================================================================
def eval_s2_hold_loop(u):
    """
    5. AN_C04_Jopay_WaterSplash_HoldLoop (1..36, seamless 0.000000m loop!):
    Playful bouncy tabo-cradle ready stance — designed to read cleanly from behind-the-back TPS
    AND work cleanly on Unity UpperBody Layer 1 while walking/running!
    """
    w = u * 2.0 * math.pi
    s1 = math.sin(w)
    c1 = math.cos(w)
    s2 = math.sin(2.0 * w)
    c2 = math.cos(2.0 * w)

    return dict(
        # Modest pelvis angles so UpperBody Layer 1 locomotion blends cleanly in Unity!
        pelvis_dx=-0.006 + 0.008 * s1,
        pelvis_dy=0.006 * c1,
        pelvis_dz=-0.026 + 0.011 * c2,
        pelvis_pitch=-5.0 + 1.5 * c2,
        pelvis_roll=2.0 * s1,
        pelvis_yaw=-8.0 + 2.0 * s1,
        spine_pitch=-4.0 + 2.0 * c2,
        spine_roll=3.0 + 2.5 * s1,
        spine_yaw=-14.0 + 3.5 * s1,
        head_pitch=8.0 - 2.0 * c2,
        head_roll=-4.0 - 2.5 * s1,
        head_yaw=20.0 - 4.0 * s1,
        clav_lift_l=8.0 + 2.0 * c2,
        clav_lift_r=14.0 + 3.0 * c2,
        clav_fwd_l=6.0,
        clav_fwd_r=8.0,
        foot_l_xy=( 0.125, -0.075),
        foot_r_xy=(-0.125,  0.065),
        foot_l_z=0.0, foot_r_z=0.0,
        foot_l_pitch=0.0, foot_r_pitch=0.0,
        foot_l_yaw=10.0, foot_r_yaw=-14.0,
        ball_l_flat=False, ball_r_flat=False,
        knee_l_bias=Vector(( 0.15, -0.38, -0.10)),
        knee_r_bias=Vector((-0.15, -0.38, -0.10)),
        # Left hand open & bouncy wide-left (clear above waist during Run!)
        hand_l_tgt=Vector(( 0.235 + 0.012 * s1, -0.175 - 0.010 * c1, 0.595 + 0.016 * c2)),
        elbow_l_off=Vector(( 0.24,  0.16, -0.10)),
        hand_aim_l=Vector(( 0.28, -0.90,  0.24)),
        palm_l=Vector((-0.45, -0.25, -0.85)),
        hand_curl_l=0.14, hand_spread_l=0.72, grip_l='open',
        # Right hand cradling bright blue tabo clearly OUTSIDE right silhouette!
        hand_r_tgt=Vector((-0.240 - 0.010 * s1, -0.180 + 0.012 * c1, 0.640 + 0.018 * c2)),
        elbow_r_off=Vector((-0.27,  0.16, -0.08)),
        hand_aim_r=Vector((-0.18, -0.95,  0.22 + 0.06 * s2)),
        palm_r=Vector(( 0.92, -0.14, -0.30)),
        hand_curl_r=0.90, hand_spread_r=0.08, grip_r='bar',
        bag_out_deg=6.0 + 2.0 * s1, bag_back_deg=4.0,
        tabo_tilt_deg=0.0,
    )


def eval_s2_equip(u):
    """4. AN_C04_Jopay_WaterSplash_Equip (1..18): Sweeps her bright tabo up eagerly in right hand!"""
    ready = eval_jopay_ready(0.0)
    hold0 = eval_s2_hold_loop(0.0)

    if u < 0.34:
        t = smoothstep(u / 0.34)
        dip = dict(
            pelvis_dx=-0.012, pelvis_dy=0.010, pelvis_dz=-0.062,
            pelvis_pitch=-11.0, pelvis_roll=4.0, pelvis_yaw=-14.0,
            spine_pitch=-9.0, spine_roll=5.0, spine_yaw=-18.0,
            head_pitch=10.0, head_roll=6.0, head_yaw=14.0,
            clav_lift_l=6.0, clav_lift_r=-2.0, clav_fwd_l=6.0, clav_fwd_r=-6.0,
            foot_l_xy=( 0.125, -0.070), foot_r_xy=(-0.125,  0.060),
            foot_l_z=0.0, foot_r_z=0.0,
            foot_l_yaw=10.0, foot_r_yaw=-14.0,
            knee_l_bias=Vector(( 0.15, -0.38, -0.10)),
            knee_r_bias=Vector((-0.15, -0.38, -0.10)),
            hand_l_tgt=Vector(( 0.22, -0.15, 0.54)),
            elbow_l_off=Vector(( 0.22, 0.16, -0.12)),
            hand_aim_l=Vector(( 0.18, -0.84, -0.45)),
            palm_l=Vector((-0.75, -0.25, -0.55)),
            hand_curl_l=0.25, hand_spread_l=0.50, grip_l='open',
            hand_r_tgt=Vector((-0.21,  0.01, 0.45)),
            elbow_r_off=Vector((-0.24, 0.22, -0.06)),
            hand_aim_r=Vector((-0.15, -0.55, -0.82)),
            palm_r=Vector(( 0.90, -0.20,  0.25)),
            hand_curl_r=0.90, hand_spread_r=0.08, grip_r='bar',
            bag_out_deg=8.0, bag_back_deg=4.0,
        )
        return blend_pose_dicts(ready, dip, t)

    elif u < 0.72:
        tc = clamp((u - 0.34) / 0.38)
        t_over = ease_out_back(tc, s=1.25)
        dip = eval_s2_equip(0.339)
        flourish = dict(
            pelvis_dx=-0.008, pelvis_dy=-0.005, pelvis_dz=-0.014,
            pelvis_pitch=-4.0, pelvis_roll=-3.0, pelvis_yaw=-10.0,
            spine_pitch=-2.0, spine_roll=-2.0, spine_yaw=-16.0,
            head_pitch=12.0, head_roll=-8.0, head_yaw=22.0,
            clav_lift_l=10.0, clav_lift_r=22.0, clav_fwd_l=8.0, clav_fwd_r=10.0,
            foot_l_xy=( 0.125, -0.075), foot_r_xy=(-0.125,  0.065),
            foot_l_z=0.0, foot_r_z=0.0,
            foot_l_yaw=10.0, foot_r_yaw=-14.0,
            knee_l_bias=Vector(( 0.15, -0.38, -0.10)),
            knee_r_bias=Vector((-0.15, -0.38, -0.10)),
            hand_l_tgt=Vector(( 0.25, -0.19, 0.64)),
            elbow_l_off=Vector(( 0.24, 0.14, -0.10)),
            hand_aim_l=Vector(( 0.30, -0.90,  0.30)),
            palm_l=Vector((-0.40, -0.25, -0.88)),
            hand_curl_l=0.10, hand_spread_l=0.80, grip_l='open',
            hand_r_tgt=Vector((-0.255, -0.195, 0.725)),
            elbow_r_off=Vector((-0.27, 0.14, -0.06)),
            hand_aim_r=Vector((-0.22, -0.90,  0.36)),
            palm_r=Vector(( 0.88, -0.18, -0.35)),
            hand_curl_r=0.90, hand_spread_r=0.08, grip_r='bar',
            bag_out_deg=8.0, bag_back_deg=4.0,
        )
        res = blend_pose_dicts(dip, flourish, tc)
        res["hand_r_tgt"] = Vector((res["hand_r_tgt"].x, res["hand_r_tgt"].y, lerp(dip["hand_r_tgt"].z, flourish["hand_r_tgt"].z, clamp(t_over, 0.0, 1.06))))
        return res

    else:
        t = smoothstep((u - 0.72) / 0.28)
        flourish = eval_s2_equip(0.719)
        return blend_pose_dicts(flourish, hold0, t)


def eval_s2_cast(u):
    """
    6. AN_C04_Jopay_WaterSplash_Cast (1..28):
    BIG JOYFUL 360-DEG WIDE-ARC OVERHEAD-TO-HORIZONTAL TABO SPLASH WAVE!
      f1..6   : Springy knee crouch anticipation, scooping tabo low-left-front
      f6..11  : Joyful lift sweeping tabo HIGH OVERHEAD arcing left-to-front
      f11..19 : MASSIVE WIDE-HORIZONTAL 360-DEG SPLASH WHIP across front -> wide-right -> back-right
                (Peak TPS silhouette at f14..16: huge spread arms, dynamic torso twist, tilted tabo clear in sky!)
      f19..28 : Springy knee bounce follow-through back to grounded ready stance!
    """
    hold0 = eval_s2_hold_loop(0.0)
    ready = eval_jopay_ready(0.0)

    if u < 0.20:
        t = smoothstep(u / 0.20)
        coil = dict(
            pelvis_dx=0.020, pelvis_dy=0.015, pelvis_dz=-0.088,
            pelvis_pitch=-16.0, pelvis_roll=-8.0, pelvis_yaw=22.0,
            spine_pitch=-14.0, spine_roll=-8.0, spine_yaw=30.0,
            head_pitch=22.0, head_roll=8.0, head_yaw=-36.0,
            clav_lift_l=8.0, clav_lift_r=14.0, clav_fwd_l=-10.0, clav_fwd_r=18.0,
            foot_l_xy=( 0.145, -0.095), foot_r_xy=(-0.145,  0.085),
            foot_l_z=0.0, foot_r_z=0.0,
            foot_l_pitch=0.0, foot_r_pitch=0.0,
            foot_l_yaw=14.0, foot_r_yaw=-16.0,
            knee_l_bias=Vector(( 0.18, -0.40, -0.06)),
            knee_r_bias=Vector((-0.18, -0.38, -0.06)),
            hand_l_tgt=Vector(( 0.265,  0.020, 0.560)),
            elbow_l_off=Vector(( 0.26,  0.18, -0.10)),
            hand_aim_l=Vector(( 0.72,  0.35, -0.58)),
            palm_l=Vector((-0.35, -0.60, -0.70)),
            hand_curl_l=0.14, hand_spread_l=0.78, grip_l='open',
            hand_r_tgt=Vector(( 0.020, -0.255, 0.530)),
            elbow_r_off=Vector((-0.24, -0.06, -0.12)),
            hand_aim_r=Vector(( 0.55, -0.80, -0.22)),
            palm_r=Vector(( 0.72,  0.55, -0.40)),
            hand_curl_r=0.90, hand_spread_r=0.08, grip_r='bar',
            bag_out_deg=14.0, bag_back_deg=10.0,
            tabo_tilt_deg=10.0,
        )
        return blend_pose_dicts(hold0, coil, t)

    elif u < 0.38:
        t = ease_out_cubic((u - 0.20) / 0.18)
        coil = eval_s2_cast(0.199)
        overhead = dict(
            pelvis_dx=0.010, pelvis_dy=-0.010, pelvis_dz=-0.036,
            pelvis_pitch=4.0, pelvis_roll=-4.0, pelvis_yaw=12.0,
            spine_pitch=10.0, spine_roll=-4.0, spine_yaw=14.0,
            head_pitch=14.0, head_roll=6.0, head_yaw=-18.0,
            clav_lift_l=24.0, clav_lift_r=36.0, clav_fwd_l=4.0, clav_fwd_r=8.0,
            foot_l_xy=( 0.145, -0.095), foot_r_xy=(-0.145,  0.085),
            foot_l_z=0.0, foot_r_z=0.0,
            foot_l_pitch=0.0, foot_r_pitch=0.0,
            foot_l_yaw=14.0, foot_r_yaw=-16.0,
            knee_l_bias=Vector(( 0.18, -0.40, -0.08)),
            knee_r_bias=Vector((-0.18, -0.38, -0.08)),
            hand_l_tgt=Vector(( 0.295, -0.105, 0.735)),
            elbow_l_off=Vector(( 0.26,  0.12, -0.06)),
            hand_aim_l=Vector(( 0.80, -0.32,  0.50)),
            palm_l=Vector((-0.30, -0.82, -0.48)),
            hand_curl_l=0.06, hand_spread_l=0.92, grip_l='open',
            # HIGH OVERHEAD ARC CRESTING CLEAR ABOVE HEAD!
            hand_r_tgt=Vector((-0.145, -0.160, 0.880)),
            elbow_r_off=Vector((-0.26,  0.04,  0.06)),
            hand_aim_r=Vector((-0.25, -0.65,  0.72)),
            palm_r=Vector(( 0.78, -0.50, -0.35)),
            hand_curl_r=0.90, hand_spread_r=0.08, grip_r='bar',
            bag_out_deg=18.0, bag_back_deg=-6.0,
            tabo_tilt_deg=24.0,
        )
        return blend_pose_dicts(coil, overhead, t)

    elif u < 0.68:
        # EXPLOSIVE WIDE-HORIZONTAL 360-DEG SPLASH WAVE!
        s = (u - 0.38) / 0.30
        overhead = eval_s2_cast(0.379)
        # Smooth circular polar sweep around Jopay's right shoulder & wide out-right -> back-right!
        ang = lerp(deg(24.0), deg(132.0), ease_out_cubic(s))  # 0=front-right, 90=far wide-right, 132=wide back-right
        rad = 0.265 + 0.025 * math.sin(s * math.pi)  # natural bent-elbow dynamic curve (NOT stiff stick!)
        hx = -0.05 - rad * math.sin(ang)
        hy = -0.04 - rad * math.cos(ang)
        hz = lerp(0.84, 0.70, smoothstep(s)) + 0.055 * math.sin(s * math.pi)
        aim_radial = Vector((-math.sin(ang), -math.cos(ang), 0.24 - 0.18 * s)).normalized()

        splash_peak = dict(
            pelvis_dx=-0.028, pelvis_dy=-0.020, pelvis_dz=-0.088 + 0.024 * math.sin(s * math.pi),
            pelvis_pitch=-14.0, pelvis_roll=12.0, pelvis_yaw=-30.0,
            spine_pitch=-10.0, spine_roll=14.0, spine_yaw=-46.0,
            head_pitch=18.0, head_roll=-14.0, head_yaw=48.0,
            clav_lift_l=24.0, clav_lift_r=30.0, clav_fwd_l=16.0, clav_fwd_r=-18.0,
            foot_l_xy=( 0.165, -0.125), foot_r_xy=(-0.165,  0.110),
            foot_l_z=0.0, foot_r_z=0.0,
            foot_l_pitch=0.0, foot_r_pitch=0.0,
            foot_l_yaw=16.0, foot_r_yaw=-24.0,
            knee_l_bias=Vector(( 0.20, -0.42, -0.05)),
            knee_r_bias=Vector((-0.20, -0.38, -0.05)),
            # LEFT ARM BENT DYNAMICALLY IN JOYFUL COUNTER-SWEEP ARC (ZERO T-pose stiffness!)
            hand_l_tgt=Vector(( 0.255, -0.175, 0.735)),
            elbow_l_off=Vector(( 0.28,  0.12, -0.16)),
            hand_aim_l=Vector(( 0.72, -0.35,  0.60)),
            palm_l=Vector((-0.25, -0.82, -0.50)),
            hand_curl_l=0.05, hand_spread_l=0.96, grip_l='open',
            # RIGHT ARM + TABO SWEPT WIDE-HIGH-OUTWARD CARVING THE 360-DEG WATER WAVE!
            hand_r_tgt=Vector((hx, hy, hz)),
            elbow_r_off=Vector((-0.26,  0.14, -0.14)),
            hand_aim_r=aim_radial,
            palm_r=Vector(( 0.35, -0.40, -0.84)),
            hand_curl_r=0.90, hand_spread_r=0.08, grip_r='bar',
            bag_out_deg=8.0, bag_back_deg=4.0,
            tabo_tilt_deg=56.0,
        )
        res = blend_pose_dicts(overhead, splash_peak, ease_out_cubic(min(1.0, s * 1.45)))
        # Keep exact circular arc hand trajectory throughout the whip!
        res["hand_r_tgt"] = Vector((hx, hy, hz))
        res["hand_aim_r"] = aim_radial
        res["tabo_tilt_deg"] = 28.0 + 30.0 * math.sin(s * math.pi)
        return res

    else:
        t = smoothstep((u - 0.68) / 0.32)
        end_whip = eval_s2_cast(0.679)
        # Springy athletic rebound before settling into ready stance (keeps soles flat grounded!)
        res = blend_pose_dicts(end_whip, ready, t)
        res["pelvis_dz"] = min(-0.024, res["pelvis_dz"] + 0.012 * math.sin(t * math.pi))
        return res


# ===========================================================================
# SKILL 3 — PEPPER TAG (Equip, HoldLoop, LungeTag)
# Mischievous fiery Sili Labuyo freeze-tag!
# ===========================================================================
def eval_s3_hold_loop(u):
    """
    8. AN_C04_Jopay_PepperTag_HoldLoop (1..36, seamless 0.000000m loop!):
    Cheeky taya pounce-ready hold, waggling her fiery sili labuyo playfully near her right shoulder!
    UpperBody Layer 1 movement-aware (modest pelvis angles, crisp high arm silhouettes)!
    """
    w = u * 2.0 * math.pi
    s1 = math.sin(w)
    c1 = math.cos(w)
    s2 = math.sin(2.0 * w)
    c2 = math.cos(2.0 * w)

    return dict(
        pelvis_dx=-0.008 + 0.008 * s1,
        pelvis_dy=-0.006 + 0.006 * c1,
        pelvis_dz=-0.048 + 0.012 * c2,
        pelvis_pitch=-9.0 + 1.5 * c2,
        pelvis_roll=2.5 * s1,
        pelvis_yaw=-10.0 + 2.5 * s1,
        spine_pitch=-9.0 + 2.0 * c2,
        spine_roll=4.5 + 2.5 * s1,
        spine_yaw=-16.0 + 4.0 * s1,
        head_pitch=14.0 - 2.0 * c2,
        head_roll=-9.0 + 5.0 * s1,       # mischievous playful head tilt!
        head_yaw=24.0 - 5.0 * s1,
        clav_lift_l=10.0 + 2.0 * c2,
        clav_lift_r=18.0 + 3.5 * c1,
        clav_fwd_l=12.0,
        clav_fwd_r=-8.0,
        foot_l_xy=( 0.135, -0.105),
        foot_r_xy=(-0.135,  0.095),
        foot_l_z=0.0, foot_r_z=0.0,
        foot_l_pitch=0.0, foot_r_pitch=0.0,
        foot_l_yaw=10.0, foot_r_yaw=-18.0,
        ball_l_flat=False, ball_r_flat=False,
        knee_l_bias=Vector(( 0.16, -0.40, -0.06)),
        knee_r_bias=Vector((-0.16, -0.38, -0.06)),
        # Left elbow bent crisp (~85 deg) like a nimble cheeky tagger crouched to pounce!
        hand_l_tgt=Vector(( 0.195 + 0.012 * s1, -0.215 + 0.012 * c1, 0.565 + 0.015 * c2)),
        elbow_l_off=Vector(( 0.26,  0.16, -0.10)),
        hand_aim_l=Vector(( 0.08, -0.92,  0.34)),
        palm_l=Vector((-0.30, -0.35, -0.88)),
        hand_curl_l=0.14, hand_spread_l=0.82, grip_l='open',
        # Right hand holding fiery sili labuyo clearly OUTSIDE right shoulder & hair silhouette, playfully WAGGLING!
        hand_r_tgt=Vector((-0.272 + 0.018 * s2, -0.185 - 0.014 * c2, 0.725 + 0.018 * c1)),
        elbow_r_off=Vector((-0.29,  0.14, -0.10)),
        hand_aim_r=Vector((-0.30 + 0.24 * s2, -0.86,  0.38 + 0.12 * c2)),
        palm_r=Vector(( 0.86, -0.28, -0.34)),
        hand_curl_r=0.52, hand_spread_r=0.18, grip_r='pinch',
        blink_l=0.0, blink_r=0.0,
        bag_out_deg=6.0 + 1.5 * s1, bag_back_deg=3.0,
    )


def eval_s3_equip(u):
    """7. AN_C04_Jopay_PepperTag_Equip (1..18): Plucks fiery sili labuyo & holds mischievously near shoulder!"""
    ready = eval_jopay_ready(0.0)
    hold0 = eval_s3_hold_loop(0.0)

    if u < 0.34:
        t = smoothstep(u / 0.34)
        pluck = dict(
            pelvis_dx=-0.015, pelvis_dy=0.008, pelvis_dz=-0.056,
            pelvis_pitch=-10.0, pelvis_roll=4.0, pelvis_yaw=-14.0,
            spine_pitch=-8.0, spine_roll=5.0, spine_yaw=-18.0,
            head_pitch=4.0, head_roll=8.0, head_yaw=-12.0,
            clav_lift_l=6.0, clav_lift_r=0.0, clav_fwd_l=6.0, clav_fwd_r=-4.0,
            foot_l_xy=( 0.130, -0.085), foot_r_xy=(-0.130,  0.075),
            foot_l_z=0.0, foot_r_z=0.0,
            foot_l_yaw=10.0, foot_r_yaw=-16.0,
            knee_l_bias=Vector(( 0.16, -0.40, -0.08)),
            knee_r_bias=Vector((-0.16, -0.38, -0.08)),
            hand_l_tgt=Vector(( 0.22, -0.16, 0.54)),
            elbow_l_off=Vector(( 0.22, 0.16, -0.12)),
            hand_aim_l=Vector(( 0.15, -0.88, -0.35)),
            palm_l=Vector((-0.75, -0.25, -0.58)),
            hand_curl_l=0.22, hand_spread_l=0.60, grip_l='open',
            hand_r_tgt=Vector((-0.185, -0.04, 0.445)),
            elbow_r_off=Vector((-0.24, 0.20, -0.06)),
            hand_aim_r=Vector(( 0.10, -0.60, -0.78)),
            palm_r=Vector(( 0.90, -0.15,  0.22)),
            hand_curl_r=0.52, hand_spread_r=0.18, grip_r='pinch',
            bag_out_deg=8.0, bag_back_deg=4.0,
        )
        return blend_pose_dicts(ready, pluck, t)

    elif u < 0.72:
        tc = clamp((u - 0.34) / 0.38)
        t_over = ease_out_back(tc, s=1.25)
        pluck = eval_s3_equip(0.339)
        show = dict(hold0)
        show["pelvis_dz"] = -0.018
        show["head_roll"] = -12.0
        show["hand_r_tgt"] = Vector((-0.255, -0.135, 0.790))
        show["blink_l"] = 0.0
        show["blink_r"] = 0.45 * math.sin(tc * math.pi)  # cheeky wink!
        res = blend_pose_dicts(pluck, show, tc)
        res["hand_r_tgt"] = Vector((res["hand_r_tgt"].x, res["hand_r_tgt"].y, lerp(pluck["hand_r_tgt"].z, show["hand_r_tgt"].z, clamp(t_over, 0.0, 1.06))))
        return res

    else:
        t = smoothstep((u - 0.72) / 0.28)
        show = eval_s3_equip(0.719)
        return blend_pose_dicts(show, hold0, t)


def eval_s3_lunge_tag(u):
    """
    9. AN_C04_Jopay_PepperTag_LungeTag (1..24):
    Explosive forward lunge & dramatic one-hand shoulder-poke tag ("SILI!"),
    then playful recoil hop back to athletic guard!
    """
    hold0 = eval_s3_hold_loop(0.0)
    ready = eval_jopay_ready(0.0)

    if u < 0.20:
        t = smoothstep(u / 0.20)
        coil = dict(
            pelvis_dx=-0.020, pelvis_dy=0.035, pelvis_dz=-0.088,
            pelvis_pitch=-14.0, pelvis_roll=6.0, pelvis_yaw=-24.0,
            spine_pitch=-10.0, spine_roll=6.0, spine_yaw=-30.0,
            head_pitch=18.0, head_roll=-6.0, head_yaw=44.0,
            clav_lift_l=12.0, clav_lift_r=20.0, clav_fwd_l=14.0, clav_fwd_r=-18.0,
            foot_l_xy=( 0.135, -0.115), foot_r_xy=(-0.135,  0.115),
            foot_l_z=0.0, foot_r_z=0.0,
            foot_l_pitch=0.0, foot_r_pitch=0.0,
            foot_l_yaw=10.0, foot_r_yaw=-22.0,
            knee_l_bias=Vector(( 0.16, -0.40, -0.06)),
            knee_r_bias=Vector((-0.16, -0.36, -0.06)),
            hand_l_tgt=Vector(( 0.22, -0.24, 0.60)),
            elbow_l_off=Vector(( 0.24, 0.12, -0.10)),
            hand_aim_l=Vector(( 0.14, -0.96, 0.20)),
            palm_l=Vector((-0.30, -0.15, -0.94)),
            hand_curl_l=0.10, hand_spread_l=0.86, grip_l='open',
            hand_r_tgt=Vector((-0.260,  0.025, 0.720)),
            elbow_r_off=Vector((-0.28,  0.18, -0.04)),
            hand_aim_r=Vector((-0.15, -0.94, 0.28)),
            palm_r=Vector(( 0.92, -0.15, -0.25)),
            hand_curl_r=0.52, hand_spread_r=0.18, grip_r='pinch',
            bag_out_deg=12.0, bag_back_deg=8.0,
        )
        return blend_pose_dicts(hold0, coil, t)

    elif u < 0.46:
        # EXPLOSIVE FORWARD LUNGE & ONE-HAND SHOULDER-POKE TAG ("SILI!") — PEAK AT f10..11!
        t = ease_out_cubic((u - 0.20) / 0.26)
        coil = eval_s3_lunge_tag(0.199)
        poke = dict(
            pelvis_dx=-0.018, pelvis_dy=-0.105, pelvis_dz=-0.118,
            pelvis_pitch=-24.0, pelvis_roll=-10.0, pelvis_yaw=26.0,
            spine_pitch=-22.0, spine_roll=-10.0, spine_yaw=42.0,
            head_pitch=34.0, head_roll=10.0, head_yaw=-42.0,
            clav_lift_l=16.0, clav_lift_r=24.0, clav_fwd_l=-22.0, clav_fwd_r=28.0,
            foot_l_xy=( 0.155, -0.230), foot_r_xy=(-0.140,  0.175),
            foot_l_z=0.0, foot_r_z=0.024,
            foot_l_pitch=0.0, foot_r_pitch=-32.0,
            foot_l_yaw=8.0, foot_r_yaw=-14.0,
            ball_l_flat=False, ball_r_flat=True,
            knee_l_bias=Vector(( 0.17, -0.46, -0.02)),
            knee_r_bias=Vector((-0.16, -0.36, -0.16)),
            # LEFT ARM BENT ATHLETICALLY & WHIPPED HIGH-BACK-LEFT (sprinter-tagger action line!)
            hand_l_tgt=Vector(( 0.265,  0.090, 0.615)),
            elbow_l_off=Vector(( 0.26,  0.22, -0.14)),
            hand_aim_l=Vector(( 0.65,  0.55,  0.52)),
            palm_l=Vector((-0.30,  0.40, -0.86)),
            hand_curl_l=0.06, hand_spread_l=0.95, grip_l='open',
            # RIGHT ARM SHOOTS EXPLOSIVELY FORWARD & CLEAR OUTSIDE RIGHT SHOULDER POKING SILI!
            hand_r_tgt=Vector((-0.205, -0.355, 0.635)),
            elbow_r_off=Vector((-0.27, -0.04, -0.08)),
            hand_aim_r=Vector((-0.26, -0.95,  0.16)),
            palm_r=Vector(( 0.92, -0.18, -0.30)),
            hand_curl_r=0.35, hand_spread_r=0.14, grip_r='poke',
            bag_out_deg=8.0, bag_back_deg=6.0,
        )
        return blend_pose_dicts(coil, poke, t)

    elif u < 0.72:
        # PLAYFUL RECOIL HOP BACK ("TAYA! CAN'T CATCH ME!")
        s = (u - 0.46) / 0.26
        poke = eval_s3_lunge_tag(0.459)
        arc = math.sin(s * math.pi)
        hop = dict(
            pelvis_dx=0.008, pelvis_dy=0.042, pelvis_dz=0.048 * arc - 0.015 * (1.0 - arc),
            pelvis_pitch=8.0 * arc, pelvis_roll=6.0 * arc, pelvis_yaw=-10.0,
            spine_pitch=8.0 * arc, spine_roll=6.0 * arc, spine_yaw=-12.0,
            head_pitch=6.0, head_roll=-10.0 * arc, head_yaw=16.0,
            clav_lift_l=18.0, clav_lift_r=22.0, clav_fwd_l=6.0, clav_fwd_r=-6.0,
            foot_l_xy=( 0.135, -0.095), foot_r_xy=(-0.135,  0.075),
            foot_l_z=0.072 * arc, foot_r_z=0.092 * arc,
            foot_l_pitch=-16.0 * arc, foot_r_pitch=-22.0 * arc,
            foot_l_yaw=10.0, foot_r_yaw=-14.0,
            ball_l_flat=False, ball_r_flat=False,
            knee_l_bias=Vector(( 0.18, -0.40, -0.04)),
            knee_r_bias=Vector((-0.18, -0.38, -0.04)),
            hand_l_tgt=Vector(( 0.275, -0.115, 0.655)),
            elbow_l_off=Vector(( 0.25,  0.16, -0.08)),
            hand_aim_l=Vector(( 0.72, -0.45,  0.52)),
            palm_l=Vector((-0.35, -0.82, -0.45)),
            hand_curl_l=0.08, hand_spread_l=0.90, grip_l='open',
            hand_r_tgt=Vector((-0.255, -0.105, 0.745)),
            elbow_r_off=Vector((-0.27,  0.16, -0.06)),
            hand_aim_r=Vector((-0.35, -0.80,  0.48)),
            palm_r=Vector(( 0.86, -0.30, -0.38)),
            hand_curl_r=0.52, hand_spread_r=0.18, grip_r='pinch',
            bag_out_deg=18.0, bag_back_deg=-10.0,
        )
        return blend_pose_dicts(poke, hop, ease_out_cubic(min(1.0, s * 1.4)))

    else:
        # Cushioned crouch landing -> grounded athletic guard!
        s = (u - 0.72) / 0.28
        hop_end = eval_s3_lunge_tag(0.719)
        crouch = dict(ready)
        crouch["pelvis_dz"] = -0.088
        crouch["pelvis_pitch"] = -12.0
        crouch["spine_pitch"] = -10.0
        crouch["head_pitch"] = 16.0
        crouch["foot_l_xy"] = ( 0.140, -0.080)
        crouch["foot_r_xy"] = (-0.140,  0.070)
        crouch["hand_l_tgt"] = Vector(( 0.25, -0.13, 0.48))
        crouch["hand_r_tgt"] = Vector((-0.25, -0.13, 0.50))
        if s < 0.42:
            return blend_pose_dicts(hop_end, crouch, ease_out_cubic(s / 0.42))
        else:
            return blend_pose_dicts(crouch, ready, smoothstep((s - 0.42) / 0.58))


# ===========================================================================
# SHARED TARGET CLIPS (81 Canonical Bones — Proportion-Adaptive for ALL 12 Kids!)
# Exposed directly for Unity multi-character native exporter!
# ===========================================================================
def eval_shared_sili_frozen(u):
    """
    10. AN_Shared_Target_Sili_Frozen (1..30, seamless 0.000000m loop!):
    AUTHENTIC Filipino Sili-Tubig ("Sili-sili maanghang! Tubig-tubig malamig!") tagged freeze pose!
      - Both grounded flat feet locked stiffly in place (Z = 0.000m -> unmistakably frozen/rooted!)
      - Torso leans slightly back wincing from fiery chili heat ("HAHH! ANGHANG! TUBIG!")
      - RIGHT HAND briskly fanning their burning open mouth (3 snappy cycles per loop, clear of chin/nose!)
      - LEFT HAND raised wide-left waving pleadingly for a teammate's "TUBIG!" rescue!
      - Subtle tight 6 Hz spicy chili shiver (exact integer harmonics -> 0.000000m seamless loop across all 12 kids!)
    """
    w3 = u * 2.0 * math.pi * 3.0   # 3 Hz brisk authentic mouth-fanning wave (exact integer cycles over 1..30!)
    w6 = u * 2.0 * math.pi * 6.0   # 6 Hz tight spicy chili shudder
    fan_s = math.sin(w3)
    fan_c = math.cos(w3)
    sh_a  = math.sin(w6)
    sh_b  = math.cos(w6)

    return dict(
        proportional=True,
        pelvis_dx=0.004 * sh_a,
        pelvis_dy=0.008 + 0.002 * sh_b,
        pelvis_dz=-0.068 + 0.004 * fan_c,
        pelvis_pitch=-4.0 + 1.0 * sh_b,
        pelvis_roll=-4.5 + 1.8 * fan_s,
        pelvis_yaw=12.0 + 1.5 * sh_b,
        # Upper torso leans slightly back wincing ("MAANGHANG! TUBIG!")
        spine_pitch=7.0 + 1.8 * fan_c + 1.0 * sh_b,
        spine_roll=-5.0 + 2.2 * fan_s,
        spine_yaw=16.0 - 3.5 * fan_s + 1.5 * sh_a,
        # Head tilted up-back gasping for cool air, bobbing slightly with each spicy fan!
        head_pitch=16.0 + 3.5 * fan_c,
        head_roll=8.0 - 4.5 * fan_s,
        head_yaw=-18.0 + 5.0 * fan_s,
        clav_lift_l=24.0 + 3.0 * fan_c,
        clav_lift_r=16.0 + 3.5 * fan_s,
        clav_fwd_l=-6.0,
        clav_fwd_r=18.0,
        # Both feet glued stiffly flat on ground (Z = 0.000m -> unmistakable frozen/rooted silhouette!)
        foot_l_xy=( 0.145, -0.095),
        foot_r_xy=(-0.145,  0.085),
        foot_l_z=0.0, foot_r_z=0.0,
        foot_l_pitch=0.0, foot_r_pitch=0.0,
        foot_l_yaw=14.0, foot_r_yaw=-16.0,
        ball_l_flat=False, ball_r_flat=False,
        knee_l_bias=Vector(( 0.18, -0.40, -0.05)),
        knee_r_bias=Vector((-0.18, -0.36, -0.08)),
        # LEFT ARM RAISED WIDE-LEFT WAVING PLEADINGLY FOR "TUBIG!" RESCUE (instant 25m readability!)
        hand_l_tgt=Vector(( 0.270 + 0.018 * fan_s, -0.115 + 0.012 * fan_c, 0.790 + 0.022 * fan_c)),
        elbow_l_off=Vector(( 0.30,  0.10, -0.22)),
        hand_aim_l=Vector(( 0.34 + 0.18 * fan_s, -0.18,  0.92)),
        palm_l=Vector(( 0.12, -0.96, -0.22)),
        hand_curl_l=0.04, hand_spread_l=0.96, grip_l='open',
        # RIGHT HAND BRISKLY FANNING OPEN BURNING MOUTH ("HAHH! ANGHANG!") — chin/mouth height, eyes/face 100% clear!
        hand_r_tgt=Vector((-0.140 - 0.046 * fan_s, -0.240 + 0.018 * fan_c, 0.635 + 0.016 * fan_s)),
        elbow_r_off=Vector((-0.29,  0.04, -0.22)),
        hand_aim_r=Vector(( 0.72 + 0.18 * fan_s, -0.24,  0.60 + 0.24 * fan_c)),
        palm_r=Vector(( 0.25,  0.90, -0.34)),
        hand_curl_r=0.05, hand_spread_r=0.92, grip_r='open',
        blink_l=0.14 * (0.5 + 0.5 * sh_a), blink_r=0.14 * (0.5 + 0.5 * sh_a),
    )


def eval_shared_sili_revive_rise(u):
    """
    11. AN_Shared_Target_Sili_ReviveRise (1..32):
    Splashed awake from downed kneel on C03_Inggo (and ALL 12 Youngstars via proportional=True!):
      f1..5   : Downed exhausted kneel (receiving cool tubig!)
      f5..12  : Startled awake jolt ("WHOA—COLD WATER!"), head snaps up, eyes pop open!
      f12..23 : Springs up onto grounded flat feet while briskly shaking cool water off BOTH arms!
      f23..32 : Cushioned athletic rebound -> grounded flat-sole ready stance!
    """
    ready = eval_shared_ready(0.0)

    downed = dict(
        proportional=True,
        pelvis_dx=0.0, pelvis_dy=0.015, pelvis_dz=-0.212,
        pelvis_pitch=-16.0, pelvis_roll=4.0, pelvis_yaw=6.0,
        spine_pitch=-24.0, spine_roll=4.0, spine_yaw=-4.0,
        head_pitch=-26.0, head_roll=-12.0, head_yaw=4.0,
        clav_lift_l=-6.0, clav_lift_r=-6.0, clav_fwd_l=14.0, clav_fwd_r=14.0,
        foot_l_xy=( 0.145, -0.190), foot_r_xy=(-0.105,  0.205),
        foot_l_z=0.0, foot_r_z=0.042,
        foot_l_pitch=0.0, foot_r_pitch=-44.0,
        foot_l_yaw=10.0, foot_r_yaw=-6.0,
        ball_l_flat=False, ball_r_flat=True,
        knee_l_bias=Vector(( 0.18, -0.42,  0.05)),
        knee_r_bias=Vector((-0.08, -0.34, -0.50)),
        # Slumped tired hands resting low near front knee / thigh
        hand_l_tgt=Vector(( 0.160, -0.220, 0.375)),
        elbow_l_off=Vector(( 0.24,  0.06, -0.06)),
        hand_aim_l=Vector((-0.15, -0.78, -0.60)),
        palm_l=Vector((-0.45, -0.30, -0.84)),
        hand_curl_l=0.45, hand_spread_l=0.25, grip_l='default',
        hand_r_tgt=Vector((-0.170, -0.180, 0.355)),
        elbow_r_off=Vector((-0.24,  0.10, -0.06)),
        hand_aim_r=Vector(( 0.10, -0.75, -0.65)),
        palm_r=Vector(( 0.45, -0.30, -0.84)),
        hand_curl_r=0.45, hand_spread_r=0.25, grip_r='default',
        blink_l=0.90, blink_r=0.90,
    )

    if u < 0.14:
        return downed

    elif u < 0.36:
        # SPLASHED AWAKE JOLT ("WHOA—COOL TUBIG!")
        t = ease_out_cubic((u - 0.14) / 0.22)
        jolt = dict(
            proportional=True,
            pelvis_dx=0.0, pelvis_dy=0.005, pelvis_dz=-0.190,
            pelvis_pitch=-4.0, pelvis_roll=-4.0, pelvis_yaw=-4.0,
            spine_pitch=12.0, spine_roll=-4.0, spine_yaw=4.0,
            head_pitch=24.0, head_roll=12.0, head_yaw=-10.0,
            clav_lift_l=24.0, clav_lift_r=26.0, clav_fwd_l=-8.0, clav_fwd_r=-8.0,
            foot_l_xy=( 0.145, -0.190), foot_r_xy=(-0.105,  0.205),
            foot_l_z=0.0, foot_r_z=0.042,
            foot_l_pitch=0.0, foot_r_pitch=-44.0,
            foot_l_yaw=10.0, foot_r_yaw=-6.0,
            ball_l_flat=False, ball_r_flat=True,
            knee_l_bias=Vector(( 0.18, -0.42,  0.04)),
            knee_r_bias=Vector((-0.08, -0.34, -0.50)),
            # Bent-elbow arms jerk up & outward reacting to splash of cool water!
            hand_l_tgt=Vector(( 0.250, -0.155, 0.560)),
            elbow_l_off=Vector(( 0.28,  0.14, -0.18)),
            hand_aim_l=Vector(( 0.45, -0.45,  0.76)),
            palm_l=Vector((-0.20, -0.88, -0.42)),
            hand_curl_l=0.05, hand_spread_l=0.96, grip_l='open',
            hand_r_tgt=Vector((-0.250, -0.145, 0.580)),
            elbow_r_off=Vector((-0.28,  0.14, -0.18)),
            hand_aim_r=Vector((-0.45, -0.45,  0.76)),
            palm_r=Vector(( 0.20, -0.88, -0.42)),
            hand_curl_r=0.05, hand_spread_r=0.96, grip_r='open',
            blink_l=0.0, blink_r=0.0,
        )
        return blend_pose_dicts(downed, jolt, t)

    elif u < 0.72:
        # SPRING UP ONTO GROUNDED FLAT FEET + BRISKLY SHAKE COOL WATER OFF ARMS!
        s = (u - 0.36) / 0.36
        rise = ease_out_cubic(min(1.0, s * 1.35))
        jolt = eval_shared_sili_revive_rise(0.359)
        # Double crisp water-flick shake on bent elbows & head (peak asymmetric flick at f18!)
        sh = math.sin(s * 2.0 * math.pi * 2.0 + 0.65)
        sh_env = math.sin(s * math.pi)
        pop_arc = math.sin(clamp((s - 0.25) / 0.65) * math.pi) if s > 0.25 else 0.0

        shake_up = dict(
            proportional=True,
            pelvis_dx=0.016 * sh * sh_env,
            pelvis_dy=-0.020,
            pelvis_dz=-0.072 + 0.024 * pop_arc,
            pelvis_pitch=-10.0, pelvis_roll=6.0 * sh * sh_env, pelvis_yaw=10.0 * sh * sh_env,
            spine_pitch=-4.0, spine_roll=8.0 * sh * sh_env, spine_yaw=-14.0 * sh * sh_env,
            head_pitch=16.0, head_roll=-18.0 * sh * sh_env, head_yaw=22.0 * sh * sh_env,
            clav_lift_l=18.0 + 8.0 * sh, clav_lift_r=18.0 - 8.0 * sh,
            clav_fwd_l=8.0, clav_fwd_r=8.0,
            foot_l_xy=( 0.135, -0.095), foot_r_xy=(-0.135,  0.075),
            foot_l_z=0.0, foot_r_z=0.0,
            foot_l_pitch=0.0, foot_r_pitch=0.0,
            foot_l_yaw=12.0, foot_r_yaw=-14.0,
            ball_l_flat=False, ball_r_flat=False,
            knee_l_bias=Vector(( 0.18, -0.40, -0.06)),
            knee_r_bias=Vector((-0.18, -0.38, -0.06)),
            # BENT-ELBOW ENERGETIC WATER-SHAKE FLICKS OFF BOTH FOREARMS & HANDS (ZERO T-pose!)
            hand_l_tgt=Vector(( 0.235 + 0.055 * sh, -0.210 - 0.030 * sh, 0.665 + 0.095 * sh)),
            elbow_l_off=Vector(( 0.27,  0.16, -0.22)),
            hand_aim_l=Vector(( 0.42 + 0.24 * sh, -0.74,  0.26 + 0.48 * sh)),
            palm_l=Vector((-0.25, -0.60, -0.75)),
            hand_curl_l=0.06, hand_spread_l=0.95, grip_l='open',
            hand_r_tgt=Vector((-0.235 + 0.055 * sh, -0.210 + 0.030 * sh, 0.635 - 0.095 * sh)),
            elbow_r_off=Vector((-0.27,  0.16, -0.22)),
            hand_aim_r=Vector((-0.42 + 0.24 * sh, -0.74,  0.18 - 0.48 * sh)),
            palm_r=Vector(( 0.25, -0.60, -0.75)),
            hand_curl_r=0.06, hand_spread_r=0.95, grip_r='open',
            blink_l=0.0, blink_r=0.0,
        )
        res = blend_pose_dicts(jolt, shake_up, rise)
        # Smooth right foot step-in lifting cleanly off ground briefly then planting flat by s=0.45!
        if s < 0.45:
            st = s / 0.45
            res["foot_r_z"] = lerp(0.042, 0.0, st) + 0.045 * math.sin(st * math.pi)
            res["foot_r_pitch"] = lerp(-44.0, 0.0, st)
            res["ball_r_flat"] = st < 0.25
        else:
            res["foot_r_z"] = 0.0
            res["foot_r_pitch"] = 0.0
            res["ball_r_flat"] = False
        return res

    else:
        # Cushioned athletic knee absorb -> grounded flat-sole ready stance!
        s = (u - 0.72) / 0.28
        shake_end = eval_shared_sili_revive_rise(0.719)
        crouch = dict(ready)
        crouch["pelvis_dz"] = -0.072
        crouch["pelvis_pitch"] = -10.0
        crouch["spine_pitch"] = -8.0
        crouch["head_pitch"] = 14.0
        if s < 0.38:
            return blend_pose_dicts(shake_end, crouch, ease_out_cubic(s / 0.38))
        else:
            return blend_pose_dicts(crouch, ready, smoothstep((s - 0.38) / 0.62))


# ---------------------------------------------------------------------------
# Clip Registry (Exact 11 Clips: 9 Jopay Hero + 2 Shared Target)
# ---------------------------------------------------------------------------
JOPAY_CLIPS = [
    ("AN_C04_Jopay_WaterRescue_KneelStart",  20, eval_s1_kneel_start,  False, False),
    ("AN_C04_Jopay_WaterRescue_ChannelLoop", 36, eval_s1_channel_loop, True,  False),
    ("AN_C04_Jopay_WaterRescue_FinishRise",  24, eval_s1_finish_rise,  False, False),
    ("AN_C04_Jopay_WaterSplash_Equip",       18, eval_s2_equip,        False, True),
    ("AN_C04_Jopay_WaterSplash_HoldLoop",    36, eval_s2_hold_loop,    True,  True),
    ("AN_C04_Jopay_WaterSplash_Cast",        28, eval_s2_cast,         False, True),
    ("AN_C04_Jopay_PepperTag_Equip",         18, eval_s3_equip,        False, True),
    ("AN_C04_Jopay_PepperTag_HoldLoop",      36, eval_s3_hold_loop,    True,  True),
    ("AN_C04_Jopay_PepperTag_LungeTag",      24, eval_s3_lunge_tag,    False, False),
]

TARGET_CLIPS = [
    ("AN_Shared_Target_Sili_Frozen",     30, eval_shared_sili_frozen,      True,  True),
    ("AN_Shared_Target_Sili_ReviveRise", 32, eval_shared_sili_revive_rise, False, False),
]


# ---------------------------------------------------------------------------
# Baking + Programmatic Self-QA Engine
# ---------------------------------------------------------------------------
def bake_canonical_action(arm, mesh, action_name, n_frames, eval_fn, canonical_bones):
    """Bake animation onto armature with quaternion sign-continuity & ZERO .scale fcurves."""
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
    standing_min_z_err = 0.0
    worst_floor_pen = 0.0

    sample_frames = sorted(set([
        1,
        max(1, n_frames // 5),
        max(1, (2 * n_frames) // 5),
        max(1, n_frames // 2),
        max(1, (3 * n_frames) // 5),
        max(1, (4 * n_frames) // 5),
        n_frames,
    ]))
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
            params.get("foot_l_z", 0.0) == 0.0
            and params.get("foot_r_z", 0.0) == 0.0
            and abs(params.get("foot_l_pitch", 0.0)) < 1.0
            and abs(params.get("foot_r_pitch", 0.0)) < 1.0
        )
        if check_all_grounded or is_flat_stand:
            standing_min_z_err = max(standing_min_z_err, abs(min_z))

    arm.location = saved_loc
    bpy.context.view_layer.update()

    print(
        f"  [QA] {action_name:40s} | {n_frames:2d}f | sc={scale_fc} | seam={seam_max:.5f}m | "
        f"wrTw={max_wrist_twist_deg:4.1f}d | knee=[{min_knee_bend_deg:5.1f},{max_knee_angle_deg:5.1f}]d | "
        f"sole={standing_min_z_err:.4f}m | minZ={worst_floor_pen:+.4f}m"
    )
    assert scale_fc == 0, f"FAIL: {action_name} has {scale_fc} .scale fcurves!"
    if is_loop:
        assert seam_max < 0.001, f"FAIL: {action_name} loop seam {seam_max:.6f}m >= 0.001m!"
    assert max_wrist_twist_deg <= 70.0, f"FAIL: {action_name} wrist twist {max_wrist_twist_deg:.1f}d > 70d!"
    assert standing_min_z_err <= 0.006, f"FAIL: {action_name} standing sole err {standing_min_z_err:.4f}m > 0.006m!"
    assert max_knee_angle_deg < 179.0, f"FAIL: {action_name} knee hyperextension {max_knee_angle_deg:.1f}d!"
    return dict(
        action=action_name, frames=n_frames, scale_fcurves=scale_fc,
        seam_m=round(seam_max, 6), max_wrist_twist_deg=round(max_wrist_twist_deg, 1),
        min_knee_angle_deg=round(min_knee_bend_deg, 1), max_knee_angle_deg=round(max_knee_angle_deg, 1),
        standing_min_z_err=round(standing_min_z_err, 4), worst_floor_pen=round(worst_floor_pen, 4),
    )


# ---------------------------------------------------------------------------
# Stylized Showcase Props (Classic Filipino Plastic Tabo + Fiery Sili Labuyo)
# Clean manifold bmesh props mounted in COL_Props_SiliTubig (zero rig edits!)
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


def make_principled_mat(name, base_color, roughness=0.3, metallic=0.0, coat=0.0, emission_color=None, emission_strength=0.0):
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


def build_tabo_showcase_prop(col_props):
    """
    Build stylized Filipino sky-blue plastic Tabo (water dipper) with hollow cup, rolled rim,
    ribbed ergonomic handle, and sparkling cyan water meniscus inside!
    Local origin (0,0,0) = handle grip center inside hand_r; +Y = toward cup; +Z = cup rim up.
    """
    mat_plastic = make_principled_mat("MAT_Tabo_Plastic", (0.05, 0.56, 0.94), roughness=0.22, coat=0.55)
    mat_rim     = make_principled_mat("MAT_Tabo_RimWhite", (0.86, 0.95, 1.00), roughness=0.25, coat=0.40)
    mat_water   = make_principled_mat("MAT_Tabo_Water", (0.22, 0.86, 1.00), roughness=0.06, coat=0.90,
                                      emission_color=(0.15, 0.78, 0.98), emission_strength=0.28)

    bm = bmesh.new()
    seg = 28
    cy = 0.125
    cz_bot = -0.095
    cz_top =  0.028
    r_bot = TABO_CUP_RADIUS_BOT
    r_top = TABO_CUP_RADIUS_TOP
    wt = TABO_WALL_THICK

    # Lathe profile (radius, z, mat_idx) for hollow rolled-rim cup
    profile = [
        (0.002, cz_bot, 0),
        (r_bot * 0.88, cz_bot, 0),
        (r_bot, cz_bot + 0.008, 0),
        (lerp(r_bot, r_top, 0.35), lerp(cz_bot, cz_top, 0.35), 0),
        (lerp(r_bot, r_top, 0.72), lerp(cz_bot, cz_top, 0.72), 0),
        (r_top, cz_top - 0.008, 0),
        (r_top + 0.006, cz_top - 0.003, 1),   # rolled outer lip highlight
        (r_top + 0.005, cz_top + 0.004, 1),
        (r_top - 0.002, cz_top + 0.005, 1),
        (r_top - wt, cz_top - 0.004, 0),
        (lerp(r_bot, r_top, 0.50) - wt, lerp(cz_bot, cz_top, 0.50), 0),
        (r_bot - wt, cz_bot + 0.010, 0),
        (0.002, cz_bot + 0.008, 0),
    ]
    rings = []
    for rad, z, _ in profile:
        ring = []
        for i in range(seg):
            a = 2.0 * math.pi * i / seg
            ring.append(bm.verts.new((rad * math.cos(a), cy + rad * math.sin(a), z)))
        rings.append(ring)

    for r_i in range(len(rings) - 1):
        mi = profile[r_i + 1][2]
        for i in range(seg):
            ni = (i + 1) % seg
            f = bm.faces.new((rings[r_i][i], rings[r_i][ni], rings[r_i + 1][ni], rings[r_i + 1][i]))
            f.material_index = mi
            f.smooth = True

    # Ergonomic molded handle connecting (-0.048 .. +0.068 along Y) cleanly into cup wall
    h_sections = [
        (-0.048, 0.010, 0.007, -0.004),
        (-0.036, 0.014, 0.010, -0.002),
        ( 0.000, 0.015, 0.011,  0.000),
        ( 0.036, 0.017, 0.012,  0.004),
        ( 0.068, 0.022, 0.014,  0.008),
    ]
    h_rings = []
    h_seg = 12
    for hy, hw, hh, hz in h_sections:
        ring = []
        for i in range(h_seg):
            a = 2.0 * math.pi * i / h_seg
            ring.append(bm.verts.new((hw * math.cos(a), hy, hz + hh * math.sin(a))))
        h_rings.append(ring)
    for r_i in range(len(h_rings) - 1):
        for i in range(h_seg):
            ni = (i + 1) % h_seg
            f = bm.faces.new((h_rings[r_i][i], h_rings[r_i + 1][i], h_rings[r_i + 1][ni], h_rings[r_i][ni]))
            f.material_index = 0
            f.smooth = True
    # Cap handle ends
    f_cap0 = bm.faces.new(list(reversed(h_rings[0])))
    f_cap0.material_index = 0
    f_cap1 = bm.faces.new(h_rings[-1])
    f_cap1.material_index = 0

    # Rippled sparkling cyan water meniscus inside cup
    wz = cz_top - 0.020
    wr = r_top - wt - 0.001
    w_center = bm.verts.new((0.0, cy, wz + 0.004))
    w_mid = []
    w_out = []
    for i in range(seg):
        a = 2.0 * math.pi * i / seg
        rip = 0.0025 * math.sin(4.0 * a)
        w_mid.append(bm.verts.new((wr * 0.52 * math.cos(a), cy + wr * 0.52 * math.sin(a), wz + rip)))
        w_out.append(bm.verts.new((wr * math.cos(a), cy + wr * math.sin(a), wz - 0.001)))
    for i in range(seg):
        ni = (i + 1) % seg
        f1 = bm.faces.new((w_center, w_mid[i], w_mid[ni]))
        f1.material_index = 2
        f1.smooth = True
        f2 = bm.faces.new((w_mid[i], w_out[i], w_out[ni], w_mid[ni]))
        f2.material_index = 2
        f2.smooth = True

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("SM_Prop_Tabo_Showcase")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat_plastic)
    me.materials.append(mat_rim)
    me.materials.append(mat_water)

    tabo_obj = bpy.data.objects.new("SM_Prop_Tabo_Showcase", me)
    pivot = bpy.data.objects.new("PROP_Tabo_Pivot", None)
    pivot.empty_display_type = 'PLAIN_AXES'
    pivot.empty_display_size = 0.08
    link_exclusively(pivot, col_props)
    link_exclusively(tabo_obj, col_props)
    tabo_obj.parent = pivot
    return pivot, tabo_obj


def build_sili_showcase_prop(col_props):
    """
    Build stylized vivid red Filipino Sili Labuyo chili pepper (glossy curved pod + green star calyx & stem).
    Local origin (0,0,0) = calyx pinch point held in hand_r; pod curves forward along +Y.
    """
    mat_pod  = make_principled_mat("MAT_Sili_Pod",  (0.95, 0.05, 0.02), roughness=0.14, coat=0.85,
                                   emission_color=(0.95, 0.12, 0.02), emission_strength=0.22)
    mat_stem = make_principled_mat("MAT_Sili_Stem", (0.12, 0.60, 0.10), roughness=0.38, coat=0.20)

    bm = bmesh.new()
    seg = 16
    # Curved chili pod from Y=0.004 to Y=0.125 with tapered spicy tip curving playfully up (+Z)
    pod_specs = [
        (0.002, 0.000, 0.0095),
        (0.017, 0.001, 0.0175),
        (0.038, 0.005, 0.0185),
        (0.062, 0.011, 0.0160),
        (0.086, 0.020, 0.0112),
        (0.107, 0.031, 0.0062),
        (0.124, 0.042, 0.0020),
    ]
    p_rings = []
    for py, pz, pr in pod_specs:
        ring = []
        for i in range(seg):
            a = 2.0 * math.pi * i / seg
            ring.append(bm.verts.new((pr * math.cos(a), py, pz + pr * math.sin(a))))
        p_rings.append(ring)
    for r_i in range(len(p_rings) - 1):
        for i in range(seg):
            ni = (i + 1) % seg
            f = bm.faces.new((p_rings[r_i][i], p_rings[r_i][ni], p_rings[r_i + 1][ni], p_rings[r_i + 1][i]))
            f.material_index = 0
            f.smooth = True
    tip_v = bm.verts.new((0.0, 0.130, 0.046))
    for i in range(seg):
        ni = (i + 1) % seg
        f = bm.faces.new((p_rings[-1][i], p_rings[-1][ni], tip_v))
        f.material_index = 0
        f.smooth = True
    f_base = bm.faces.new(list(reversed(p_rings[0])))
    f_base.material_index = 1

    # Green calyx crown + curved stem extending along -Y
    s_specs = [
        ( 0.014,  0.001, 0.0152),
        ( 0.005,  0.000, 0.0125),
        (-0.004, -0.001, 0.0050),
        (-0.018,  0.002, 0.0036),
        (-0.034,  0.010, 0.0030),
    ]
    s_rings = []
    for sy, sz, sr in s_specs:
        ring = []
        for i in range(seg):
            a = 2.0 * math.pi * i / seg
            # Subtle 5-lobe star calyx at front ring
            lobe = 1.0 + (0.18 * math.cos(5.0 * a) if sy > 0.010 else 0.0)
            ring.append(bm.verts.new((sr * lobe * math.cos(a), sy, sz + sr * lobe * math.sin(a))))
        s_rings.append(ring)
    for r_i in range(len(s_rings) - 1):
        for i in range(seg):
            ni = (i + 1) % seg
            f = bm.faces.new((s_rings[r_i][i], s_rings[r_i + 1][i], s_rings[r_i + 1][ni], s_rings[r_i][ni]))
            f.material_index = 1
            f.smooth = True
    f_st = bm.faces.new(s_rings[-1])
    f_st.material_index = 1

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("SM_Prop_Sili_Showcase")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat_pod)
    me.materials.append(mat_stem)

    sili_obj = bpy.data.objects.new("SM_Prop_Sili_Showcase", me)
    pivot = bpy.data.objects.new("PROP_Sili_Pivot", None)
    pivot.empty_display_type = 'PLAIN_AXES'
    pivot.empty_display_size = 0.06
    link_exclusively(pivot, col_props)
    link_exclusively(sili_obj, col_props)
    sili_obj.parent = pivot
    return pivot, sili_obj


def place_tabo_in_hand(pivot, arm, pour_tilt_deg=0.0):
    """Seat Tabo handle firmly inside Jopay's curled right hand, cup extending forward along hand aim."""
    pb = arm.pose.bones["hand_r"]
    hm = arm.matrix_world @ pb.matrix
    hand_origin = hm.translation
    hand_y = hm.to_3x3().col[1].normalized()

    rest_r = pb.bone.matrix_local.to_3x3().normalized()
    palm_loc = rest_r.inverted() @ Vector((1.0, 0.0, 0.0))
    palm_loc.y = 0.0
    palm_loc.normalize()
    palm_w = (hm.to_3x3() @ palm_loc).normalized()

    # Handle forward (+Y) points along hand aim; cup up (+Z) stays roughly vertical-up tilted by pour_tilt_deg
    t_y = hand_y
    up_hint = Vector((0.0, 0.0, 1.0))
    t_x = t_y.cross(up_hint)
    if t_x.length < 1e-4:
        t_x = Vector((1.0, 0.0, 0.0))
    t_x.normalize()
    t_z = t_x.cross(t_y).normalized()

    rot3 = Matrix((t_x, t_y, t_z)).transposed()
    if abs(pour_tilt_deg) > 1e-3:
        # Tilt cup forward-left around handle/side axis so water pours visibly!
        rot3 = rot3 @ Euler((deg(-pour_tilt_deg * 0.75), deg(pour_tilt_deg * 0.55), 0.0), 'XYZ').to_matrix()

    grip_pos = hand_origin + hand_y * PALM_GRIP_OFFSET + palm_w * 0.012
    pivot.matrix_world = Matrix.Translation(grip_pos) @ rot3.to_4x4()


def place_sili_in_hand(pivot, arm):
    """Seat fiery Sili Labuyo stem cleanly inside Jopay's right thumb-index pinch grip!"""
    pb = arm.pose.bones["hand_r"]
    hm = arm.matrix_world @ pb.matrix
    hand_origin = hm.translation
    hand_y = hm.to_3x3().col[1].normalized()

    rest_r = pb.bone.matrix_local.to_3x3().normalized()
    palm_loc = rest_r.inverted() @ Vector((1.0, 0.0, 0.0))
    palm_loc.y = 0.0
    palm_loc.normalize()
    palm_w = (hm.to_3x3() @ palm_loc).normalized()

    s_y = hand_y
    up_hint = Vector((0.0, 0.0, 1.0))
    s_x = s_y.cross(up_hint)
    if s_x.length < 1e-4:
        s_x = Vector((1.0, 0.0, 0.0))
    s_x.normalize()
    s_z = s_x.cross(s_y).normalized()

    grip_pos = hand_origin + hand_y * (PALM_GRIP_OFFSET + 0.008) + palm_w * 0.006
    pivot.matrix_world = Matrix.Translation(grip_pos) @ Matrix((s_x, s_y, s_z)).transposed().to_4x4()


def append_inggo(col_inggo):
    want = {
        "C03_Inggo_Armature", "C03_Inggo_LOD0",
        "SM_WaistRope_C03_Inggo_LOD0", "SOCKET_AmmoPouch_R", "SM_Prop_AmmoPouch_LOD0",
    }
    before = set(bpy.data.objects)
    with bpy.data.libraries.load(INGGO_BLEND, link=False) as (data_from, data_to):
        data_to.objects = [n for n in data_from.objects if n in want]
    new_objs = [o for o in bpy.data.objects if o not in before]
    for o in new_objs:
        link_exclusively(o, col_inggo)
        o.hide_viewport = False
        o.hide_render = False
    i_arm = bpy.data.objects["C03_Inggo_Armature"]
    i_mesh = bpy.data.objects["C03_Inggo_LOD0"]
    i_arm.location = Vector((INGGO_STAGE_X, 0.0, 0.0))
    i_arm.rotation_euler = Euler((0.0, 0.0, 0.0), 'XYZ')
    bpy.context.view_layer.update()
    print(f"[STAGE] Appended witness target {i_arm.name} ({len(i_arm.data.bones)} bones) at X={INGGO_STAGE_X:.2f}m")
    return i_arm, i_mesh


def setup_studio_stage_and_lighting():
    col_stage = get_or_create_collection("COL_Stage_Lighting")

    old_floor = bpy.data.objects.get("SM_Showcase_Floor")
    if old_floor:
        bpy.data.objects.remove(old_floor, do_unlink=True)
    me = bpy.data.meshes.new("SM_Showcase_Floor")
    s = 8.0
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
    checker.inputs["Scale"].default_value = 32.0
    checker.inputs["Color1"].default_value = (0.36, 0.38, 0.41, 1.0)
    checker.inputs["Color2"].default_value = (0.30, 0.32, 0.35, 1.0)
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
    wbg.inputs["Color"].default_value = (0.44, 0.68, 0.92, 1.0)
    wbg.inputs["Strength"].default_value = 0.85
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

    add_light("LGT_Sun_Key",  'SUN',  3.4, (1.00, 0.95, 0.86), ( 2.0, -3.0, 5.0), ( 48.0,  18.0, -28.0))
    add_light("LGT_Fill_Sky", 'AREA', 95.0, (0.76, 0.88, 1.00), (-3.0, -2.5, 2.2), ( 68.0,   0.0, -52.0), size=3.5)
    add_light("LGT_Rim_Back", 'AREA', 85.0, (1.00, 0.92, 0.78), ( 0.8,  3.2, 2.4), (-62.0,   0.0,   8.0), size=2.8)

    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_EEVEE'
    sc.render.fps = FPS
    sc.render.fps_base = 1.0
    sc.view_settings.view_transform = 'AgX'
    try:
        sc.view_settings.look = 'AgX - Punchy'
    except Exception:
        pass
    sc.view_settings.exposure = 0.08


def run():
    print("\n======================================================================")
    print("  C04_JOPAY (DEFENDER — SILI-TUBIG) 11-CLIP ANIMATION PIPELINE")
    print("======================================================================")

    bpy.ops.wm.open_mainfile(filepath=JOPAY_BLEND)
    bpy.context.scene.render.fps = FPS

    jopay_arm = bpy.data.objects["C04_Jopay_Armature"]
    jopay_mesh = bpy.data.objects["C04_Jopay_LOD0"]
    jopay_bones = sorted(b.name for b in jopay_arm.data.bones)
    print(f"[RIG] C04_Jopay_Armature loaded: {len(jopay_bones)} bones (81 canonical + 3 bag)")

    # Remove slingshot objects cleanly from Sili-Tubig showcase (leaving canonical armature untouched!)
    for rm_name in ("SM_Prop_Slingshot_LOD0", "SM_Prop_Slingshot_LOD1", "SM_Prop_Slingshot_LOD2", "ARM_Prop_Slingshot", "SOCKET_Slingshot_L"):
        ob = bpy.data.objects.get(rm_name)
        if ob:
            bpy.data.objects.remove(ob, do_unlink=True)

    # Remove unneeded LOD1/LOD2 character copies from showcase viewport clutter if hidden/overlapping
    for lod_name in ("C04_Jopay_LOD1", "C04_Jopay_LOD2", "SM_WaistRope_C04_Jopay_LOD1", "SM_WaistRope_C04_Jopay_LOD2", "SM_Prop_AmmoPouch_LOD1", "SM_Prop_AmmoPouch_LOD2"):
        ob = bpy.data.objects.get(lod_name)
        if ob:
            ob.hide_viewport = True
            ob.hide_render = True

    col_props = get_or_create_collection("COL_Props_SiliTubig")
    col_inggo = get_or_create_collection("COL_Target_C03_Inggo")

    tabo_pivot, _ = build_tabo_showcase_prop(col_props)
    sili_pivot, _ = build_sili_showcase_prop(col_props)
    inggo_arm, inggo_mesh = append_inggo(col_inggo)
    inggo_bones = sorted(b.name for b in inggo_arm.data.bones)
    assert len(inggo_bones) == 81, f"Expected 81 canonical bones on C03_Inggo, got {len(inggo_bones)}"
    setup_studio_stage_and_lighting()

    print("\n--- Baking & Auditing 9 C04_Jopay Sili-Tubig Clips ---")
    qa_reports = []
    for name, n_frames, fn, is_loop, grounded in JOPAY_CLIPS:
        bake_canonical_action(jopay_arm, jopay_mesh, name, n_frames, fn, jopay_bones)
        qa_reports.append(audit_action(jopay_arm, jopay_mesh, name, n_frames, is_loop, grounded, jopay_bones, fn))

    print("\n--- Baking & Auditing 2 Shared Target Clips on C03_Inggo_Armature (81 canonical bones) ---")
    for t_name, t_frames, t_fn, t_loop, t_grounded in TARGET_CLIPS:
        bake_canonical_action(inggo_arm, inggo_mesh, t_name, t_frames, t_fn, inggo_bones)
        qa_reports.append(audit_action(inggo_arm, inggo_mesh, t_name, t_frames, t_loop, t_grounded, inggo_bones, t_fn))

    # Also cross-check BOTH shared target clips directly on C04_Jopay's shorter legs to prove 12-kid portability!
    print("\n--- Cross-Checking Shared Target Portability on Shortest Rig (C04_Jopay) ---")
    for t_name, t_frames, t_fn, t_loop, t_grounded in TARGET_CLIPS:
        tmp_name = f"_QA_PORT_{t_name}"
        bake_canonical_action(jopay_arm, jopay_mesh, tmp_name, t_frames, t_fn, jopay_bones)
        audit_action(jopay_arm, jopay_mesh, tmp_name, t_frames, t_loop, t_grounded, jopay_bones, t_fn)
        bpy.data.actions.remove(bpy.data.actions[tmp_name])
        sk_tmp = bpy.data.actions.get(f"SK_{tmp_name}")
        if sk_tmp:
            bpy.data.actions.remove(sk_tmp)

    # Leave showcase blend posed cleanly at WaterSplash_HoldLoop frame 1 & Target Sili_Frozen frame 1!
    jopay_arm.animation_data.action = bpy.data.actions["AN_C04_Jopay_WaterSplash_HoldLoop"]
    inggo_arm.animation_data.action = bpy.data.actions["AN_Shared_Target_Sili_Frozen"]
    bpy.context.scene.frame_start = 1
    bpy.context.scene.frame_end = 36
    bpy.context.scene.frame_set(1)
    bpy.context.view_layer.update()

    place_tabo_in_hand(tabo_pivot, jopay_arm, pour_tilt_deg=0.0)
    place_sili_in_hand(sili_pivot, jopay_arm)
    sili_pivot.hide_viewport = True
    sili_pivot.hide_render = True
    for ch in sili_pivot.children:
        ch.hide_viewport = True
        ch.hide_render = True

    os.makedirs(os.path.dirname(OUT_BLEND), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
    print(f"\n[SUCCESS] Saved {OUT_BLEND} with ALL 11 clips (0 .scale fcurves, QA PASSED)!")
    return {"blend": OUT_BLEND, "clips": len(qa_reports), "qa": qa_reports}


if __name__ == "__main__":
    run()
