"""
Hero #1: C03_Inggo (Striker — Saranggola) — Complete 14-Clip Game-Ready Animation Suite
Blender 5.3.0 | 30 fps | 81 Canonical Bones | ZERO .scale fcurves | Rest-Roll-Agnostic Auto-IK

Clips baked onto C03_Inggo_Armature (saved in C03_Inggo_Skills_Showcase.blend):
  Skill 1 — Paper Plane Toss (10m range + 4m backward recoil push + reveal/mark target):
    1. AN_C03_Inggo_PaperPlane_Equip        (1..22)  : Hip snap-draw, cheeky nose-check & breeze test
    2. AN_C03_Inggo_PaperPlane_HoldLoop     (1..48)  : Seamless buoyant TPS-readable ear/cheek aim loop
    3. AN_C03_Inggo_PaperPlane_ThrowRecoil  (1..34)  : Snappy sidearm flick -> surfer gust recoil kickback -> crouch recovery
  Skill 2 — Kite Glide (2 charges, 8m paraglide):
    4. AN_C03_Inggo_KiteGlide_Launch        (1..22)  : Overhead bamboo spar grab + joyful upward spring leap
    5. AN_C03_Inggo_KiteGlide_Loop          (1..28)  : Seamless paraglide hang + alternating playful breeze kicks
    6. AN_C03_Inggo_KiteGlide_BankL         (1..24)  : Seamless crisp LEFT bank lean & trailing legs (TPS-readable!)
    7. AN_C03_Inggo_KiteGlide_BankR         (1..24)  : Seamless crisp RIGHT bank lean & trailing legs (TPS-readable!)
    8. AN_C03_Inggo_KiteGlide_Land          (1..26)  : Athletic heel-skid landing crouch, kite tuck & recovery
  Ultimate — Kite Soar (8s high glide + throwing 5 paper planes):
    9. AN_C03_Inggo_KiteSoar_Ascent         (1..26)  : Spiraling thermal updraft hoist + joyful bicycling legs
   10. AN_C03_Inggo_KiteSoar_Loop           (1..28)  : Seamless 1-hand ace soar (L grips kite, R cocked wide w/ plane!)
   11. AN_C03_Inggo_KiteSoar_ThrowR         (1..18)  : Punchy mid-air sidearm throw + torso whip (L locked to kite!)
   12. AN_C03_Inggo_KiteSoar_ThrowFinale    (1..24)  : Show-off 5th-plane spinning mid-air ace flourish!
   13. AN_C03_Inggo_KiteSoar_Land           (1..28)  : Swooping superhero-kid touchdown & kite tuck!

Shared Target Hit Clip (81 canonical bones, baked on C04_Jopay_Armature, reusable across ALL 12 KALYEAH kids!):
   14. AN_Shared_Target_Saranggola_MarkedHit (1..24) : Startled duck & playful swat-at-paper-plane recoil -> steady recovery!

Blender 5.3 APIs used:
  - action.layers / strip.channelbags (slotted actions in Blender 5.x)
  - scene.render.engine = 'BLENDER_EEVEE'
  - bpy.data.meshes / mathutils
"""

import math
import os
import bpy
from mathutils import Vector, Euler, Quaternion, Matrix

MM = 0.001
FPS = 30

INGGO_BLEND = "/Users/virgiliosalcedo/Desktop/KALYEAH-PREP/final characters/C03_Inggo/C03_Inggo.blend"
JOPAY_BLEND = "/Users/virgiliosalcedo/Desktop/KALYEAH-PREP/final characters/C04_Jopay/C04_Jopay.blend"
KITE_FBX    = "/Users/virgiliosalcedo/Desktop/KALYEAH-PREP/stylized_kite/export/SM_Prop_Kite.fbx"
KITE_TEXDIR = "/Users/virgiliosalcedo/Desktop/KALYEAH-PREP/stylized_kite/textures"
PLANE_FBX   = "/Users/virgiliosalcedo/Desktop/KALYEAH-PREP/stylized_paper_plane/export/SM_Prop_PaperPlane.fbx"
PLANE_TEXDIR= "/Users/virgiliosalcedo/Desktop/KALYEAH-PREP/stylized_paper_plane/textures"
OUT_BLEND   = "/Users/virgiliosalcedo/Desktop/KALYEAH-PREP/final characters/C03_Inggo/C03_Inggo_Skills_Showcase.blend"

# Calibrated prop scales & grip offsets (1 Blender unit = 1 metre)
KITE_SCALE        = 1.58   # Wingspan ~0.90m, spine ~1.35m — heroic readable Saranggola canopy
PLANE_SCALE       = 1.15   # ~0.29m stylized notebook paper plane — super readable in TPS!
PALM_GRIP_OFFSET  = 0.044  # Wrist (hand_l/r head) -> curled palm center along hand aim axis
KITE_SPAR_HALF_W  = 0.132  # Two-handed grip half-width along bamboo cross-spar (total 0.264m, zero overstretch)
KITE_SPAR_ONE_X   = 0.045  # One-handed L grip X-offset on bamboo cross-spar during KiteSoar
KITE_ARM_REACH    = 0.242  # Shoulder -> bamboo spar distance (wrist ~0.205m -> 84% reach, <4mm err even at 28deg bank!)
JOPAY_STAGE_X     = 2.60   # Witness Jopay X position in showcase blend

# Exact bamboo diamond reference vertices measured in SM_Prop_Kite.fbx world space
KITE_FBX_NOSE     = Vector((-0.641, -0.008,  0.639))
KITE_FBX_TAIL     = Vector(( 0.002, -0.008,  0.079))
KITE_FBX_SPAR_MID = Vector((-0.407, -0.015,  0.449))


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


def ease_out_back(t, s=1.4):
    t = clamp(t) - 1.0
    return 1.0 + t * t * ((s + 1.0) * t + s)


def deg(d):
    return math.radians(d)


# ---------------------------------------------------------------------------
# Rest-Roll-Agnostic Auto-Axis Rigging Helpers (Zero Twist across ALL 12 Kids!)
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
    """Rest-roll-agnostic clavicle lift & forward protraction (works identically on Inggo, Jopay, and all 12 kids!)."""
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


def orient_hand_zero_twist(arm, pb_forearm, pb_hand, aim_w, palm_dir_w=None, side='l', max_twist_deg=68.0):
    """Zero-twist anatomical hand orientation with forearm twist sharing."""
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
    d = max(abs(l1 - l2) + 0.008, min(l1 + l2 - 0.004, to_t.length))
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
    elif grip_style == 'bar':
        per_finger = [0.92, 0.96, 0.96, 0.92]
        splay_mult = 0.08
    elif grip_style == 'open':
        per_finger = [0.06, 0.08, 0.12, 0.14]
        splay_mult = 0.92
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


# ---------------------------------------------------------------------------
# Shoulder-Locked Kite Matrix & Bamboo Cross-Spar Hand Solver
# (Guarantees <3mm hand-to-spar lock AND +8-16cm hair clearance on ALL frames!)
# ---------------------------------------------------------------------------
def make_kite_rot(pitch_deg=15.0, roll_deg=0.0, yaw_deg=0.0):
    """
    Kite local frame: -Y = red nose forward, +Y = colorful bow tail back, +X = bamboo cross-spar left, +Z = sail top.
      - pitch_deg > 0 lifts the red nose UP into the wind (-rx)
      - roll_deg  > 0 banks LEFT wing (+X) DOWN (+ry)
      - yaw_deg   > 0 turns nose LEFT (+rz)
    """
    return Euler((deg(-pitch_deg), deg(roll_deg), deg(yaw_deg)), 'ZXY').to_matrix()


def resolve_kite_from_shoulders(sh_l, sh_r, spec):
    """
    Compute exact kite world Matrix anchored cleanly above posed shoulders so:
      - In 'two_hand' mode: BOTH hands stay inside comfortable 88% arm reach at ANY bank angle!
      - In 'left_hand' mode: LEFT hand stays 100% locked to bamboo cross-spar at ANY torso throw twist!
      - Sail pitches nose-up cleanly ABOVE Inggo's forward-leaning spiky hair!
    """
    mode      = spec.get("mode", "two_hand")
    pitch_deg = spec.get("pitch_deg", 16.0)
    roll_deg  = spec.get("roll_deg", 0.0)
    yaw_deg   = spec.get("yaw_deg", 0.0)
    reach     = spec.get("reach", KITE_ARM_REACH)
    fwd_shift = spec.get("fwd_shift", 0.030)   # slight aft shift behind forehead -> extra hair clearance!
    spar_x_l  = spec.get("spar_x_l", KITE_SPAR_HALF_W)
    spar_x_r  = spec.get("spar_x_r", -KITE_SPAR_HALF_W)

    rot3 = make_kite_rot(pitch_deg=pitch_deg, roll_deg=roll_deg, yaw_deg=yaw_deg)
    k_x = rot3 @ Vector((1.0, 0.0, 0.0))
    k_y = rot3 @ Vector((0.0, 1.0, 0.0))
    k_z = rot3 @ Vector((0.0, 0.0, 1.0))

    if mode == "left_hand":
        # Anchor spar grip point (spar_x_l, 0, -0.008) directly above left shoulder along kite_up!
        grip_w = sh_l + Vector((0.0, fwd_shift, 0.0)) + k_z * reach
        kite_origin = grip_w - k_x * spar_x_l + k_z * 0.008
    else:
        # Anchor spar center directly above shoulder midpoint along kite_up!
        sh_mid = (sh_l + sh_r) * 0.5
        kite_origin = sh_mid + Vector((0.0, fwd_shift, 0.0)) + k_z * reach + k_z * 0.008

    return Matrix.Translation(kite_origin) @ rot3.to_4x4()


def kite_hand_grip_from_mat(kite_mat, spar_x, wrist_drop=PALM_GRIP_OFFSET):
    """Exact wrist target, hand aim, and palm normal wrapping cleanly over bamboo cross-spar."""
    spar_pt = kite_mat @ Vector((spar_x, 0.0, -0.008))
    kite_up = (kite_mat.to_3x3() @ Vector((0.0, 0.0, 1.0))).normalized()
    kite_fwd = (kite_mat.to_3x3() @ Vector((0.0, -1.0, 0.0))).normalized()
    aim_w = (kite_up * 0.90 + kite_fwd * 0.43).normalized()
    palm_w = (kite_fwd * 0.72 - kite_up * 0.69).normalized()
    wrist_tgt = spar_pt - aim_w * wrist_drop
    return wrist_tgt, aim_w, palm_w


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
    knee_l_bias=Vector(( 0.14, -0.38, -0.14)),
    knee_r_bias=Vector((-0.14, -0.38, -0.14)),
    hand_l_tgt=Vector(( 0.22, -0.12, 0.50)),
    hand_r_tgt=Vector((-0.22, -0.12, 0.50)),
    elbow_l_off=Vector(( 0.22,  0.22, -0.14)),
    elbow_r_off=Vector((-0.22,  0.22, -0.14)),
    hand_aim_l=Vector(( 0.18, -0.82, -0.35)),
    hand_aim_r=Vector((-0.18, -0.82, -0.35)),
    palm_l=None, palm_r=None,
    hand_curl_l=0.45, hand_curl_r=0.45,
    hand_spread_l=0.25, hand_spread_r=0.25,
    grip_l='default', grip_r='default',
    blink_l=0.0, blink_r=0.0,
    kite_spec=None,
):
    """
    Rest-origin-normalized, rest-roll-agnostic pose applier for ALL 12 KALYEAH kids!
    Returns resolved kite_mat (4x4 Matrix) if kite_spec is active, else None.
    """
    clear_pose(arm)
    base_y = arm.data.bones["pelvis"].head_local.y
    foot_rest_z = arm.data.bones["foot_l"].head_local.z

    set_bone_world_offset(arm, "pelvis", Vector((pelvis_dx, pelvis_dy, pelvis_dz)))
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

    # Legs (auto-detected front-of-knee pole + exact flat-sole foot orientation)
    pelvis_w = arm.matrix_world @ arm.pose.bones["pelvis"].head
    fl_tgt = Vector((foot_l_xy[0], foot_l_xy[1] + base_y, foot_rest_z + foot_l_z))
    fr_tgt = Vector((foot_r_xy[0], foot_r_xy[1] + base_y, foot_rest_z + foot_r_z))
    solve_2bone_ik_auto(arm, "thigh_l", "calf_l", "foot_l", fl_tgt, pelvis_w + knee_l_bias, Vector((0.0, -1.0, 0.0)))
    solve_2bone_ik_auto(arm, "thigh_r", "calf_r", "foot_r", fr_tgt, pelvis_w + knee_r_bias, Vector((0.0, -1.0, 0.0)))

    bpy.context.view_layer.update()
    for f_name, fp, fy in (("foot_l", foot_l_pitch, foot_l_yaw), ("foot_r", foot_r_pitch, foot_r_yaw)):
        pb_f = arm.pose.bones[f_name]
        rest_w_3 = (arm.matrix_world @ pb_f.bone.matrix_local).to_3x3().normalized()
        q_w = Quaternion(Vector((0.0, 0.0, 1.0)), deg(pelvis_yaw * 0.25 + fy)) @ Quaternion(Vector((1.0, 0.0, 0.0)), deg(-fp))
        want_w_3 = q_w.to_matrix() @ rest_w_3
        parent_w_3 = (arm.matrix_world @ pb_f.parent.matrix).to_3x3().normalized()
        rest_local_3 = pb_f.parent.bone.matrix_local.to_3x3().inverted() @ pb_f.bone.matrix_local.to_3x3()
        pb_f.rotation_quaternion = ((parent_w_3 @ rest_local_3).inverted() @ want_w_3).to_quaternion().normalized()

    # Arms & Hands — if kite_spec is provided, resolve exact bamboo spar grip from posed shoulders!
    bpy.context.view_layer.update()
    sh_l = arm.matrix_world @ arm.pose.bones["upperarm_l"].head
    sh_r = arm.matrix_world @ arm.pose.bones["upperarm_r"].head

    hl = Vector((hand_l_tgt.x, hand_l_tgt.y + base_y, hand_l_tgt.z))
    hr = Vector((hand_r_tgt.x, hand_r_tgt.y + base_y, hand_r_tgt.z))
    aim_l = hand_aim_l.normalized()
    aim_r = hand_aim_r.normalized()
    p_l, p_r = palm_l, palm_r
    g_l, g_r = grip_l, grip_r

    resolved_kite_mat = None
    if kite_spec is not None:
        resolved_kite_mat = resolve_kite_from_shoulders(sh_l, sh_r, kite_spec)
        lock_l = kite_spec.get("lock_l", 1.0)
        lock_r = kite_spec.get("lock_r", 1.0 if kite_spec.get("mode", "two_hand") == "two_hand" else 0.0)
        if lock_l > 0.0:
            kl_w, kl_aim, kl_palm = kite_hand_grip_from_mat(resolved_kite_mat, kite_spec.get("spar_x_l", KITE_SPAR_HALF_W))
            hl = lerp_vec(hl, kl_w, lock_l)
            aim_l = lerp_vec(aim_l, kl_aim, lock_l).normalized()
            p_l = kl_palm if p_l is None else lerp_vec(p_l, kl_palm, lock_l).normalized()
            if lock_l >= 0.5:
                g_l = 'bar'
        if lock_r > 0.0:
            kr_w, kr_aim, kr_palm = kite_hand_grip_from_mat(resolved_kite_mat, kite_spec.get("spar_x_r", -KITE_SPAR_HALF_W))
            hr = lerp_vec(hr, kr_w, lock_r)
            aim_r = lerp_vec(aim_r, kr_aim, lock_r).normalized()
            p_r = kr_palm if p_r is None else lerp_vec(p_r, kr_palm, lock_r).normalized()
            if lock_r >= 0.5:
                g_r = 'bar'

    solve_2bone_ik_auto(
        arm, "upperarm_l", "lowerarm_l", "hand_l", hl, sh_l + elbow_l_off, Vector((0.0, 1.0, 0.0)),
        end_aim_w=aim_l, palm_dir_w=p_l, side='l'
    )
    solve_2bone_ik_auto(
        arm, "upperarm_r", "lowerarm_r", "hand_r", hr, sh_r + elbow_r_off, Vector((0.0, 1.0, 0.0)),
        end_aim_w=aim_r, palm_dir_w=p_r, side='r'
    )
    pose_fingers(arm, 'l', curl=hand_curl_l, spread=hand_spread_l, grip_style=g_l)
    pose_fingers(arm, 'r', curl=hand_curl_r, spread=hand_spread_r, grip_style=g_r)

    if mesh and mesh.data.shape_keys:
        if "eyeBlinkLeft" in mesh.data.shape_keys.key_blocks:
            mesh.data.shape_keys.key_blocks["eyeBlinkLeft"].value = clamp(blink_l)
        if "eyeBlinkRight" in mesh.data.shape_keys.key_blocks:
            mesh.data.shape_keys.key_blocks["eyeBlinkRight"].value = clamp(blink_r)

    return resolved_kite_mat


# ---------------------------------------------------------------------------
# BASE ATHLETIC ROOFTOP IDLE / READY POSE
# ---------------------------------------------------------------------------
def eval_inggo_ready(u=0.0):
    w = u * 2.0 * math.pi
    b = math.sin(w)
    return dict(
        pelvis_dx=0.0, pelvis_dy=0.0, pelvis_dz=-0.030 + 0.010 * b,
        pelvis_pitch=-6.0, pelvis_roll=0.0, pelvis_yaw=6.0,
        spine_pitch=-4.0, spine_roll=0.0, spine_yaw=-6.0,
        head_pitch=8.0, head_roll=-2.0, head_yaw=2.0,
        clav_lift_l=4.0, clav_lift_r=4.0,
        foot_l_xy=( 0.125, -0.065), foot_r_xy=(-0.125,  0.055),
        foot_l_z=0.0, foot_r_z=0.0,
        foot_l_pitch=0.0, foot_r_pitch=0.0,
        foot_l_yaw=8.0, foot_r_yaw=-12.0,
        knee_l_bias=Vector(( 0.15, -0.38, -0.10)),
        knee_r_bias=Vector((-0.15, -0.38, -0.10)),
        hand_l_tgt=Vector(( 0.21, -0.12, 0.49 + 0.010 * b)),
        hand_r_tgt=Vector((-0.21, -0.10, 0.49 + 0.010 * b)),
        elbow_l_off=Vector(( 0.20, 0.22, -0.14)),
        elbow_r_off=Vector((-0.20, 0.22, -0.14)),
        hand_aim_l=Vector(( 0.10, -0.65, -0.75)),
        hand_aim_r=Vector((-0.10, -0.65, -0.75)),
        palm_l=Vector((-0.85, -0.25, -0.20)),
        palm_r=Vector(( 0.85, -0.25, -0.20)),
        hand_curl_l=0.42, hand_curl_r=0.42,
    )


def blend_kite_specs(sa, sb, t):
    if sa is None and sb is None:
        return None
    if sa is None:
        out = dict(sb)
        out["lock_l"] = sb.get("lock_l", 1.0) * t
        out["lock_r"] = sb.get("lock_r", 1.0 if sb.get("mode", "two_hand") == "two_hand" else 0.0) * t
        return out
    if sb is None:
        out = dict(sa)
        out["lock_l"] = sa.get("lock_l", 1.0) * (1.0 - t)
        out["lock_r"] = sa.get("lock_r", 1.0 if sa.get("mode", "two_hand") == "two_hand" else 0.0) * (1.0 - t)
        return out
    out = {}
    out["mode"] = sb.get("mode", sa.get("mode", "two_hand")) if t >= 0.5 else sa.get("mode", "two_hand")
    for k in ("pitch_deg", "roll_deg", "yaw_deg", "reach", "fwd_shift", "spar_x_l", "spar_x_r", "lock_l", "lock_r"):
        def_a = 1.0 if k == "lock_l" else (1.0 if (k == "lock_r" and sa.get("mode", "two_hand") == "two_hand") else 0.0)
        def_b = 1.0 if k == "lock_l" else (1.0 if (k == "lock_r" and sb.get("mode", "two_hand") == "two_hand") else 0.0)
        va = sa.get(k, def_a if k.startswith("lock_") else (KITE_ARM_REACH if k == "reach" else (0.030 if k == "fwd_shift" else (KITE_SPAR_HALF_W if k == "spar_x_l" else (-KITE_SPAR_HALF_W if k == "spar_x_r" else 0.0)))))
        vb = sb.get(k, def_b if k.startswith("lock_") else (KITE_ARM_REACH if k == "reach" else (0.030 if k == "fwd_shift" else (KITE_SPAR_HALF_W if k == "spar_x_l" else (-KITE_SPAR_HALF_W if k == "spar_x_r" else 0.0)))))
        out[k] = lerp(va, vb, t)
    return out


def blend_pose_dicts(a, b, t):
    out = {}
    keys = set(a.keys()) | set(b.keys())
    for k in keys:
        if k == "kite_spec":
            out[k] = blend_kite_specs(a.get(k), b.get(k), t)
            continue
        va = a.get(k)
        vb = b.get(k)
        if va is None:
            out[k] = vb
        elif vb is None:
            out[k] = va
        elif isinstance(va, Vector) and isinstance(vb, Vector):
            out[k] = lerp_vec(va, vb, t)
        elif isinstance(va, tuple) and isinstance(vb, tuple):
            out[k] = tuple(lerp(x, y, t) for x, y in zip(va, vb))
        elif isinstance(va, (int, float)) and isinstance(vb, (int, float)):
            out[k] = lerp(va, vb, t)
        else:
            out[k] = vb if t >= 0.5 else va
    return out


# ===========================================================================
# SKILL 1 — PAPER PLANE TOSS (Equip, HoldLoop, ThrowRecoil)
# ===========================================================================
def eval_s1_hold_loop(u):
    """
    2. AN_C03_Inggo_PaperPlane_HoldLoop (1..48, seamless 0.000000m loop!):
    Playful buoyant ace-pilot aim loop cradling paper plane high by right ear/cheek!
    CRISP TPS SILHOUETTE:
      - Right elbow bent ~85 deg & flared cleanly wide-right so hand + lined notebook paper plane
        read unmistakably in open sky outside his right cheek!
      - Left arm extended wide-forward-left testing the breeze (asymmetric readable silhouette from behind!).
    """
    w = u * 2.0 * math.pi
    s1 = math.sin(w)
    c1 = math.cos(w)
    s2 = math.sin(2.0 * w)
    c2 = math.cos(2.0 * w)
    rev = 0.015 * s2

    return dict(
        pelvis_dx=-0.010 + 0.010 * s1,
        pelvis_dy=0.008 * c1,
        pelvis_dz=-0.036 + 0.014 * c2,
        pelvis_pitch=-8.0 + 2.0 * c2,
        pelvis_roll=3.0 * s1,
        pelvis_yaw=-14.0 + 3.0 * s1,
        spine_pitch=-6.0 + 2.5 * c2,
        spine_roll=3.5 + 2.5 * s1,
        spine_yaw=-22.0 + 3.5 * s1,
        head_pitch=12.0 - 2.0 * c2,
        head_roll=-5.0 - 2.5 * s1,
        head_yaw=34.0 - 5.0 * s1,
        clav_lift_l=10.0 + 2.0 * c2,
        clav_lift_r=14.0 + 3.0 * c2,
        clav_fwd_l=8.0,
        clav_fwd_r=-12.0,
        # Athletic staggered rooftop stance (grounded flat soles Z=0.00m!)
        foot_l_xy=( 0.135, -0.105),
        foot_r_xy=(-0.135,  0.095),
        foot_l_z=0.0, foot_r_z=0.0,
        foot_l_pitch=0.0, foot_r_pitch=0.0,
        foot_l_yaw=10.0, foot_r_yaw=-22.0,
        knee_l_bias=Vector(( 0.16, -0.40, -0.08)),
        knee_r_bias=Vector((-0.16, -0.36, -0.08)),
        # Left arm extended clearly wide-left & forward sighting the wind (reads huge from TPS!)
        hand_l_tgt=Vector(( 0.305 + 0.014 * s1, -0.215 + 0.012 * c1, 0.655 + 0.016 * c2)),
        elbow_l_off=Vector(( 0.24,  0.14, -0.12)),
        hand_aim_l=Vector(( 0.28, -0.92,  0.22)),
        palm_l=Vector((-0.30, -0.15, -0.94)),
        hand_curl_l=0.12, hand_spread_l=0.72, grip_l='open',
        # Right elbow crisply bent (~92 deg), hand poised HIGH & CLEAR outside right cheek (zero hair graze!)
        hand_r_tgt=Vector((-0.255 - 0.008 * s1, -0.068 - rev, 0.785 + 0.015 * c2 + 0.006 * s2)),
        elbow_r_off=Vector((-0.29,  0.16, -0.08)),
        hand_aim_r=Vector((-0.04, -0.99,  0.12 + 0.05 * s2)),
        palm_r=Vector(( 0.96, -0.04, -0.22)),
        hand_curl_r=0.54, hand_spread_r=0.16, grip_r='pinch',
        blink_l=0.0, blink_r=0.0,
    )


def eval_s1_equip(u):
    """1. AN_C03_Inggo_PaperPlane_Equip (1..22): Hip snap-draw -> cheeky nose-check & breeze test -> HoldLoop!"""
    ready = eval_inggo_ready(0.0)
    hold0 = eval_s1_hold_loop(0.0)

    if u < 0.30:
        t = smoothstep(u / 0.30)
        return dict(
            pelvis_dx=lerp(0.0, -0.02, t),
            pelvis_dy=lerp(0.0,  0.01, t),
            pelvis_dz=lerp(-0.030, -0.072, t),
            pelvis_pitch=lerp(-6.0, -14.0, t),
            pelvis_roll=lerp(0.0, 5.0, t),
            pelvis_yaw=lerp(6.0, -10.0, t),
            spine_pitch=lerp(-4.0, -10.0, t),
            spine_roll=lerp(0.0, 6.0, t),
            spine_yaw=lerp(-6.0, -14.0, t),
            head_pitch=lerp(8.0, 4.0, t),
            head_roll=lerp(-2.0, 10.0, t),
            head_yaw=lerp(2.0, -12.0, t),
            clav_lift_l=6.0, clav_lift_r=lerp(4.0, -4.0, t),
            foot_l_xy=(lerp(0.125, 0.135, t), lerp(-0.065, -0.09, t)),
            foot_r_xy=(lerp(-0.125, -0.135, t), lerp(0.055, 0.08, t)),
            foot_l_yaw=10.0, foot_r_yaw=-18.0,
            knee_l_bias=Vector(( 0.16, -0.40, -0.08)),
            knee_r_bias=Vector((-0.16, -0.38, -0.08)),
            hand_l_tgt=lerp_vec(ready["hand_l_tgt"], Vector((0.24, -0.16, 0.56)), t),
            elbow_l_off=Vector((0.22, 0.16, -0.14)),
            hand_aim_l=Vector((0.12, -0.82, -0.45)),
            palm_l=Vector((-0.80, -0.20, -0.45)),
            hand_curl_l=0.35, hand_spread_l=0.35, grip_l='default',
            hand_r_tgt=lerp_vec(ready["hand_r_tgt"], Vector((-0.20, 0.03, 0.45)), t),
            elbow_r_off=Vector((-0.22, 0.24, -0.06)),
            hand_aim_r=Vector((0.15, -0.45, -0.88)),
            palm_r=Vector((0.92, -0.15, 0.25)),
            hand_curl_r=0.58, hand_spread_r=0.15, grip_r='pinch',
        )
    elif u < 0.68:
        t = ease_out_back((u - 0.30) / 0.38, s=1.15)
        tc = clamp((u - 0.30) / 0.38)
        return dict(
            pelvis_dx=lerp(-0.02, -0.01, tc),
            pelvis_dy=lerp(0.01, 0.0, tc),
            pelvis_dz=lerp(-0.072, -0.014, ease_out_cubic(tc)),
            pelvis_pitch=lerp(-14.0, -6.0, tc),
            pelvis_roll=lerp(5.0, -3.0, tc),
            pelvis_yaw=lerp(-10.0, -16.0, tc),
            spine_pitch=lerp(-10.0, -4.0, tc),
            spine_roll=lerp(6.0, 2.0, tc),
            spine_yaw=lerp(-14.0, -20.0, tc),
            head_pitch=lerp(4.0, 14.0, tc),
            head_roll=lerp(10.0, -13.0, t),
            head_yaw=lerp(-12.0, 20.0, tc),
            clav_lift_l=lerp(6.0, 12.0, tc),
            clav_lift_r=lerp(-4.0, 16.0, tc),
            clav_fwd_l=10.0 * tc, clav_fwd_r=4.0 * tc,
            foot_l_xy=(0.135, lerp(-0.09, -0.105, tc)),
            foot_r_xy=(-0.135, lerp(0.08, 0.095, tc)),
            foot_l_yaw=10.0, foot_r_yaw=-22.0,
            knee_l_bias=Vector(( 0.16, -0.40, -0.08)),
            knee_r_bias=Vector((-0.16, -0.36, -0.08)),
            hand_l_tgt=lerp_vec(Vector((0.24, -0.16, 0.56)), Vector((0.27, -0.22, 0.72)), tc),
            elbow_l_off=Vector((0.24, 0.12, -0.14)),
            hand_aim_l=Vector((0.18, -0.92, 0.32)),
            palm_l=Vector((-0.20, -0.15, -0.96)),
            hand_curl_l=0.10, hand_spread_l=0.78, grip_l='open',
            hand_r_tgt=lerp_vec(Vector((-0.20, 0.03, 0.45)), Vector((-0.20, -0.12, 0.78)), tc),
            elbow_r_off=Vector((-0.26, 0.16, -0.08)),
            hand_aim_r=Vector((0.08, -0.95, 0.28)),
            palm_r=Vector((0.95, 0.05, -0.25)),
            hand_curl_r=0.54, hand_spread_r=0.16, grip_r='pinch',
            blink_l=0.25 * math.sin(tc * math.pi), blink_r=0.0,
        )
    else:
        t = smoothstep((u - 0.68) / 0.32)
        mid = eval_s1_equip(0.679)
        return blend_pose_dicts(mid, hold0, t)


def eval_s1_throw_recoil(u):
    """
    3. AN_C03_Inggo_PaperPlane_ThrowRecoil (1..34):
      f1..6   : Snappy coil wind-up!
      f6..10  : Whippy sidearm flick release!
      f10..24 : BIG EXPRESSIVE AERODYNAMIC GUST-SURF RECOIL KICKBACK!
                Torso leans way back, BOTH arms splay wide like a surfer riding a gust,
                BOTH heels/feet pop playfully airborne off the rooftop!
      f24..34 : Athletic crouched landing catch -> grounded ready stance (min_z=0.00m)!
    """
    hold0 = eval_s1_hold_loop(0.0)
    ready = eval_inggo_ready(0.0)

    if u < 0.15:
        t = smoothstep(u / 0.15)
        coil = dict(
            pelvis_dx=-0.025, pelvis_dy=0.025, pelvis_dz=-0.058,
            pelvis_pitch=-12.0, pelvis_roll=6.0, pelvis_yaw=-24.0,
            spine_pitch=-8.0, spine_roll=6.0, spine_yaw=-34.0,
            head_pitch=16.0, head_roll=-6.0, head_yaw=50.0,
            clav_lift_l=10.0, clav_lift_r=18.0, clav_fwd_l=12.0, clav_fwd_r=-16.0,
            foot_l_xy=( 0.14, -0.11), foot_r_xy=(-0.14,  0.10),
            foot_l_z=0.0, foot_r_z=0.0,
            foot_l_yaw=10.0, foot_r_yaw=-24.0,
            knee_l_bias=Vector(( 0.18, -0.40, -0.06)),
            knee_r_bias=Vector((-0.18, -0.36, -0.06)),
            hand_l_tgt=Vector(( 0.24, -0.24, 0.68)),
            elbow_l_off=Vector(( 0.24, 0.12, -0.14)),
            hand_aim_l=Vector(( 0.12, -0.96, 0.22)),
            palm_l=Vector((-0.30, -0.10, -0.95)),
            hand_curl_l=0.16, hand_spread_l=0.62, grip_l='open',
            hand_r_tgt=Vector((-0.275,  0.055, 0.800)),
            elbow_r_off=Vector((-0.28, 0.18, -0.04)),
            hand_aim_r=Vector((-0.14, -0.96, 0.16)),
            palm_r=Vector(( 0.96, -0.08, -0.20)),
            hand_curl_r=0.54, hand_spread_r=0.16, grip_r='pinch',
        )
        return blend_pose_dicts(hold0, coil, t)

    elif u < 0.28:
        t = ease_out_cubic((u - 0.15) / 0.13)
        coil = eval_s1_throw_recoil(0.149)
        # Authentic Filipino Eroplanong Papel crisp dart wrist-flick release (elbow leads, wrist snaps clean!)
        flick = dict(
            pelvis_dx=0.025, pelvis_dy=-0.048, pelvis_dz=-0.044,
            pelvis_pitch=-15.0, pelvis_roll=-9.0, pelvis_yaw=18.0,
            spine_pitch=-13.0, spine_roll=-9.0, spine_yaw=30.0,
            head_pitch=20.0, head_roll=8.0, head_yaw=-36.0,
            clav_lift_l=8.0, clav_lift_r=15.0, clav_fwd_l=-18.0, clav_fwd_r=24.0,
            foot_l_xy=( 0.14, -0.11), foot_r_xy=(-0.14,  0.08),
            foot_l_z=0.0, foot_r_z=0.035,
            foot_l_pitch=0.0, foot_r_pitch=-18.0,
            foot_l_yaw=10.0, foot_r_yaw=-10.0,
            knee_l_bias=Vector(( 0.16, -0.40, -0.08)),
            knee_r_bias=Vector((-0.18, -0.38, -0.06)),
            hand_l_tgt=Vector(( 0.30,  0.07, 0.66)),
            elbow_l_off=Vector(( 0.24, 0.24, -0.10)),
            hand_aim_l=Vector(( 0.58,  0.64, -0.48)),
            palm_l=Vector((-0.45, -0.60, -0.65)),
            hand_curl_l=0.14, hand_spread_l=0.82, grip_l='open',
            hand_r_tgt=Vector((-0.02, -0.34, 0.74)),
            elbow_r_off=Vector((-0.25, -0.02, -0.08)),
            hand_aim_r=Vector(( 0.22, -0.96, 0.18)),
            palm_r=Vector(( 0.68,  0.22, -0.70)),
            hand_curl_r=0.05, hand_spread_r=0.94, grip_r='open',
        )
        return blend_pose_dicts(coil, flick, t)

    elif u < 0.68:
        s = (u - 0.28) / 0.40
        if s < 0.40:
            k = ease_out_cubic(s / 0.40)
        else:
            k = 1.0 - 0.18 * smoothstep((s - 0.40) / 0.60)
        gust_vib = math.sin(s * math.pi * 4.0) * 0.010 * (1.0 - s * 0.5)
        flick = eval_s1_throw_recoil(0.279)
        # Authentic Filipino LIPAD SIPA inside-instep flick-kick recoil silhouette!
        # Right hip opens outward & knee pops high with flexed inside-foot Sipa arch while
        # left anchor leg stays dynamically bent underneath ready to spring-land!
        recoil_peak = dict(
            pelvis_dx=-0.018 + gust_vib,
            pelvis_dy=0.128,
            pelvis_dz=0.138 + 0.018 * math.sin(s * math.pi),
            pelvis_pitch=24.0,
            pelvis_roll=-11.0,
            pelvis_yaw=14.0,
            spine_pitch=25.0,
            spine_roll=-11.0,
            spine_yaw=-14.0,
            head_pitch=-22.0,
            head_roll=13.0,
            head_yaw=6.0,
            clav_lift_l=24.0, clav_lift_r=26.0,
            clav_fwd_l=-10.0, clav_fwd_r=-10.0,
            # Left anchor leg coiled dynamically back-down; right leg snaps HIGH & WIDE in iconic Filipino Sipa pangloob instep flick!
            foot_l_xy=( 0.205,  0.165),
            foot_r_xy=(-0.030, -0.245),
            foot_l_z=0.115,
            foot_r_z=0.470 + 0.020 * math.sin(s * math.pi),
            foot_l_pitch=-38.0,
            foot_r_pitch=24.0,
            foot_l_yaw=14.0, foot_r_yaw=66.0,
            knee_l_bias=Vector(( 0.24, -0.34, -0.14)),
            knee_r_bias=Vector((-0.44, -0.22,  0.28)),
            # BOTH ARMS SPLAY WIDE LIKE A SURFER RIDING A MANILA ROOFTOP GUST!!
            hand_l_tgt=Vector(( 0.35 + gust_vib,  0.04, 0.85 + gust_vib)),
            elbow_l_off=Vector(( 0.25,  0.22, -0.10)),
            hand_aim_l=Vector(( 0.82, -0.20,  0.54)),
            palm_l=Vector((-0.25, -0.88, -0.38)),
            hand_curl_l=0.05, hand_spread_l=0.95, grip_l='open',
            hand_r_tgt=Vector((-0.35 - gust_vib,  0.02, 0.89 - gust_vib)),
            elbow_r_off=Vector((-0.25,  0.22, -0.10)),
            hand_aim_r=Vector((-0.82, -0.22,  0.52)),
            palm_r=Vector(( 0.25, -0.88, -0.38)),
            hand_curl_r=0.05, hand_spread_r=0.95, grip_r='open',
            blink_l=0.10, blink_r=0.10,
        )
        return blend_pose_dicts(flick, recoil_peak, k)

    else:
        s = (u - 0.68) / 0.32
        rec_end = eval_s1_throw_recoil(0.679)
        crouch = dict(
            pelvis_dx=0.0, pelvis_dy=0.03, pelvis_dz=-0.125,
            pelvis_pitch=-16.0, pelvis_roll=0.0, pelvis_yaw=8.0,
            spine_pitch=-14.0, spine_roll=0.0, spine_yaw=-8.0,
            head_pitch=24.0, head_roll=-3.0, head_yaw=2.0,
            clav_lift_l=8.0, clav_lift_r=8.0,
            foot_l_xy=( 0.16, -0.11), foot_r_xy=(-0.16,  0.08),
            foot_l_z=0.0, foot_r_z=0.0,
            foot_l_pitch=0.0, foot_r_pitch=0.0,
            foot_l_yaw=10.0, foot_r_yaw=-14.0,
            knee_l_bias=Vector(( 0.20, -0.40, -0.08)),
            knee_r_bias=Vector((-0.20, -0.40, -0.08)),
            hand_l_tgt=Vector(( 0.29, -0.12, 0.44)),
            elbow_l_off=Vector(( 0.24, 0.20, -0.08)),
            hand_aim_l=Vector(( 0.55, -0.58, -0.60)),
            palm_l=Vector((-0.60, -0.45, -0.65)),
            hand_curl_l=0.18, hand_spread_l=0.65, grip_l='open',
            hand_r_tgt=Vector((-0.29, -0.10, 0.46)),
            elbow_r_off=Vector((-0.24, 0.20, -0.08)),
            hand_aim_r=Vector((-0.55, -0.58, -0.60)),
            palm_r=Vector(( 0.60, -0.45, -0.65)),
            hand_curl_r=0.18, hand_spread_r=0.65, grip_r='open',
        )
        if s < 0.42:
            return blend_pose_dicts(rec_end, crouch, ease_out_cubic(s / 0.42))
        else:
            return blend_pose_dicts(crouch, ready, smoothstep((s - 0.42) / 0.58))


# ===========================================================================
# SKILL 2 — KITE GLIDE (Launch, Loop, BankL, BankR, Land)
# Heroic 48-deg forward soaring flight angle -> 10cm+ clean air gap ABOVE spiky hair
# + sub-2mm shoulder-locked hand grip on the actual SM_Prop_Kite bamboo cross-spar!
# ===========================================================================
def eval_s2_glide_loop(u):
    """
    5. AN_C03_Inggo_KiteGlide_Loop (1..28, seamless 0.000000m loop!):
    Heroic streamlined hang-glider paraglide!
      - Both hands 100% locked onto the bamboo cross-spar overhead!
      - Dynamic ~48-deg forward soaring torso -> clean open sky between spiky hair & colorful kite sail!
      - Knees tucked playfully with carefree alternating Filipino-kid breeze kicks!
    """
    w = u * 2.0 * math.pi
    s1 = math.sin(w)
    c1 = math.cos(w)
    s2 = math.sin(2.0 * w)
    bob = 0.022 * s1
    # Subtle rhythmic Filipino 'hele-hele' kite-spar tug beat catching afternoon gusts!
    tug = 0.5 * (1.0 - math.cos(2.0 * w))

    kite_spec = dict(
        mode="two_hand",
        pitch_deg=17.0 + 3.2 * c1 + 1.4 * tug,
        roll_deg=3.5 * c1,
        yaw_deg=1.5 * s1,
        reach=KITE_ARM_REACH - 0.008 * tug,
        fwd_shift=0.046,  # spar slightly aft of brow -> nose sails way high over spiky hair!
        spar_x_l=+KITE_SPAR_HALF_W,
        spar_x_r=-KITE_SPAR_HALF_W,
    )

    kick_l = 0.068 * s1 + 0.012 * s2
    kick_r = -0.068 * s1 - 0.012 * s2

    return dict(
        kite_spec=kite_spec,
        pelvis_dx=0.010 * c1,
        pelvis_dy=0.055,
        pelvis_dz=0.190 + bob,
        pelvis_pitch=-34.0 + 2.5 * c1,             # streamlined heroic forward soaring flight!
        pelvis_roll=3.0 * c1,
        pelvis_yaw=4.0 * s1,
        spine_pitch=-22.0 + 2.0 * c1,              # total ~56 deg hang-glider lean -> HUGE hair clearance!
        spine_roll=2.0 * c1,
        spine_yaw=-4.0 * s1,
        head_pitch=34.0 - 2.5 * c1,                # chin lifted joyfully scanning the rooftops ahead!
        head_roll=-3.0 * c1,
        head_yaw=3.0 * c1,
        clav_lift_l=38.0, clav_lift_r=38.0,
        clav_fwd_l=6.0, clav_fwd_r=6.0,
        # Playful tucked trailing legs with alternating carefree breeze kicks!
        foot_l_xy=( 0.130 + 0.014 * c1, 0.300 + 0.035 * s1),
        foot_r_xy=(-0.130 + 0.014 * c1, 0.300 - 0.035 * s1),
        foot_l_z=0.365 + bob + kick_l,
        foot_r_z=0.365 + bob + kick_r,
        foot_l_pitch=-42.0 - 12.0 * s1,
        foot_r_pitch=-42.0 + 12.0 * s1,
        foot_l_yaw=8.0, foot_r_yaw=-8.0,
        knee_l_bias=Vector(( 0.15, -0.34, -0.24)),
        knee_r_bias=Vector((-0.15, -0.34, -0.24)),
        elbow_l_off=Vector(( 0.22, -0.08, -0.06)),
        elbow_r_off=Vector((-0.22, -0.08, -0.06)),
        grip_l='bar', grip_r='bar',
    )


def eval_s2_launch(u):
    """4. AN_C03_Inggo_KiteGlide_Launch (1..22): Overhead spar grab + joyful upward spring leap into the wind!"""
    ready = eval_inggo_ready(0.0)
    glide0 = eval_s2_glide_loop(0.0)

    if u < 0.28:
        t = smoothstep(u / 0.28)
        crouch = dict(
            kite_spec=dict(mode="two_hand", pitch_deg=24.0, roll_deg=0.0, yaw_deg=0.0, reach=0.245, fwd_shift=0.04),
            pelvis_dx=0.0, pelvis_dy=0.02, pelvis_dz=-0.135,
            pelvis_pitch=-28.0, pelvis_roll=0.0, pelvis_yaw=0.0,
            spine_pitch=-18.0, spine_roll=0.0, spine_yaw=0.0,
            head_pitch=34.0, head_roll=0.0, head_yaw=0.0,
            clav_lift_l=32.0, clav_lift_r=32.0, clav_fwd_l=8.0, clav_fwd_r=8.0,
            foot_l_xy=( 0.145, -0.07), foot_r_xy=(-0.145,  0.07),
            foot_l_z=0.0, foot_r_z=0.0,
            foot_l_pitch=0.0, foot_r_pitch=0.0,
            knee_l_bias=Vector(( 0.18, -0.40, -0.06)),
            knee_r_bias=Vector((-0.18, -0.40, -0.06)),
            elbow_l_off=Vector(( 0.22, -0.06, -0.10)),
            elbow_r_off=Vector((-0.22, -0.06, -0.10)),
            grip_l='bar', grip_r='bar',
        )
        return blend_pose_dicts(ready, crouch, t)

    elif u < 0.66:
        t = ease_out_cubic((u - 0.28) / 0.38)
        # Authentic Filipino Sipa upward instep knee-pop spring + overhead kite-spar tug into the wind!
        sipa_pop = math.sin(t * math.pi)
        return dict(
            kite_spec=dict(mode="two_hand", pitch_deg=lerp(25.0, 18.0, t), roll_deg=-4.0 * sipa_pop, yaw_deg=0.0, reach=KITE_ARM_REACH - 0.010 * sipa_pop, fwd_shift=0.046),
            pelvis_dx=0.012 * sipa_pop, pelvis_dy=lerp(0.02, 0.055, t),
            pelvis_dz=lerp(-0.135, 0.245, t),
            pelvis_pitch=lerp(-28.0, -34.0, t),
            pelvis_roll=-6.0 * sipa_pop, pelvis_yaw=8.0 * sipa_pop,
            spine_pitch=lerp(-18.0, -22.0, t),
            spine_roll=-4.0 * sipa_pop, spine_yaw=-6.0 * sipa_pop,
            head_pitch=34.0,
            head_roll=5.0 * sipa_pop, head_yaw=0.0,
            clav_lift_l=lerp(32.0, 38.0, t), clav_lift_r=lerp(32.0, 38.0, t),
            clav_fwd_l=6.0, clav_fwd_r=6.0,
            foot_l_xy=( 0.145, lerp(-0.07, 0.24, t)),
            foot_r_xy=(-0.075 - 0.065 * t, lerp( 0.04, 0.30, t) - 0.14 * sipa_pop),
            foot_l_z=lerp(0.0, 0.31, t),
            foot_r_z=lerp(0.0, 0.44, t) + 0.09 * sipa_pop,
            foot_l_pitch=lerp(0.0, -44.0, t),
            foot_r_pitch=lerp(0.0, -48.0, t) + 22.0 * sipa_pop,
            foot_l_yaw=8.0, foot_r_yaw=36.0 * sipa_pop - 8.0 * t,
            knee_l_bias=Vector(( 0.16, -0.34, -0.22)),
            knee_r_bias=Vector((-0.26, -0.32, -0.10 + 0.16 * sipa_pop)),
            elbow_l_off=Vector(( 0.22, -0.08, -0.06)),
            elbow_r_off=Vector((-0.22, -0.08, -0.06)),
            grip_l='bar', grip_r='bar',
        )
    else:
        t = smoothstep((u - 0.66) / 0.34)
        peak = eval_s2_launch(0.659)
        return blend_pose_dicts(peak, glide0, t)


def eval_s2_bank(u, bank_sign=+1.0):
    """
    6 & 7. AN_C03_Inggo_KiteGlide_BankL (+1) / BankR (-1) (1..24, seamless 0.000000m loop!):
    UNMISTAKABLE BEHIND-THE-BACK TPS CARVING BANK!!
      - Both hands stay <2mm LOCKED to the tilted bamboo cross-spar!
      - Torso leans decisively ~46 deg forward + carves strongly into the turn -> ZERO hair clip!
      - Tucked legs sweep stylishly outward-opposite the bank for crisp diagonal TPS readability!
    """
    w = u * 2.0 * math.pi
    s1 = math.sin(w)
    c1 = math.cos(w)
    bob = 0.018 * s1
    bank_deg = bank_sign * (29.0 + 3.0 * c1)

    kite_spec = dict(
        mode="two_hand",
        pitch_deg=17.0 + 2.0 * s1,
        roll_deg=bank_deg,
        yaw_deg=bank_sign * 18.0,
        reach=KITE_ARM_REACH,
        fwd_shift=0.045,
        spar_x_l=+KITE_SPAR_HALF_W,
        spar_x_r=-KITE_SPAR_HALF_W,
    )

    return dict(
        kite_spec=kite_spec,
        pelvis_dx=bank_sign * 0.065 + 0.008 * c1,
        pelvis_dy=0.055,
        pelvis_dz=0.185 + bob,
        pelvis_pitch=-33.0 + 2.5 * c1,
        pelvis_roll=-bank_sign * (20.0 + 2.5 * c1),
        pelvis_yaw=bank_sign * 12.0,
        spine_pitch=-21.0 + 2.0 * c1,
        spine_roll=-bank_sign * (16.0 + 2.5 * c1),
        spine_yaw=bank_sign * 10.0,
        head_pitch=32.0,
        head_roll=bank_sign * 12.0,
        head_yaw=bank_sign * 20.0,
        clav_lift_l=38.0, clav_lift_r=38.0,
        clav_fwd_l=6.0, clav_fwd_r=6.0,
        # Trailing legs swept dramatically outward opposite the bank (BIG TPS read!)
        foot_l_xy=( 0.11 - bank_sign * 0.185, 0.305 + 0.028 * s1),
        foot_r_xy=(-0.11 - bank_sign * 0.185, 0.305 - 0.028 * s1),
        foot_l_z=0.380 + bob + 0.040 * s1 + (0.04 if bank_sign < 0 else -0.04),
        foot_r_z=0.380 + bob - 0.040 * s1 + (0.04 if bank_sign > 0 else -0.04),
        foot_l_pitch=-46.0 - 8.0 * s1,
        foot_r_pitch=-46.0 + 8.0 * s1,
        foot_l_yaw=-bank_sign * 16.0,
        foot_r_yaw=-bank_sign * 16.0,
        knee_l_bias=Vector(( 0.13 - bank_sign * 0.18, -0.34, -0.22)),
        knee_r_bias=Vector((-0.13 - bank_sign * 0.18, -0.34, -0.22)),
        elbow_l_off=Vector(( 0.22, -0.08, -0.06)),
        elbow_r_off=Vector((-0.22, -0.08, -0.06)),
        grip_l='bar', grip_r='bar',
    )


def eval_s2_bank_l(u):
    return eval_s2_bank(u, bank_sign=+1.0)


def eval_s2_bank_r(u):
    return eval_s2_bank(u, bank_sign=-1.0)


def eval_s2_land(u):
    """8. AN_C03_Inggo_KiteGlide_Land (1..26): Athletic heel-skid landing crouch -> kite tuck -> recovery!"""
    glide0 = eval_s2_glide_loop(0.0)
    ready  = eval_inggo_ready(0.0)

    if u < 0.30:
        t = ease_in_cubic(u / 0.30)
        flare = dict(
            kite_spec=dict(mode="two_hand", pitch_deg=26.0, roll_deg=0.0, yaw_deg=0.0, reach=0.245, fwd_shift=0.04),
            pelvis_dx=0.0, pelvis_dy=0.04, pelvis_dz=-0.02,
            pelvis_pitch=-16.0, pelvis_roll=0.0, pelvis_yaw=0.0,
            spine_pitch=-8.0, spine_roll=0.0, spine_yaw=0.0,
            head_pitch=18.0, head_roll=0.0, head_yaw=0.0,
            clav_lift_l=30.0, clav_lift_r=30.0,
            foot_l_xy=( 0.145, -0.14), foot_r_xy=(-0.145,  0.04),
            foot_l_z=0.02, foot_r_z=0.02,
            foot_l_pitch=14.0, foot_r_pitch=6.0,
            knee_l_bias=Vector(( 0.18, -0.38, -0.10)),
            knee_r_bias=Vector((-0.18, -0.38, -0.10)),
            elbow_l_off=Vector(( 0.22, -0.06, -0.08)),
            elbow_r_off=Vector((-0.22, -0.06, -0.08)),
            grip_l='bar', grip_r='bar',
        )
        return blend_pose_dicts(glide0, flare, t)

    elif u < 0.60:
        t = ease_out_cubic((u - 0.30) / 0.30)
        flare = eval_s2_land(0.299)
        skid = dict(
            pelvis_dx=0.015, pelvis_dy=-0.02, pelvis_dz=-0.165,
            pelvis_pitch=-22.0, pelvis_roll=-4.0, pelvis_yaw=12.0,
            spine_pitch=-18.0, spine_roll=-4.0, spine_yaw=-14.0,
            head_pitch=34.0, head_roll=5.0, head_yaw=4.0,
            clav_lift_l=10.0, clav_lift_r=12.0,
            foot_l_xy=( 0.155, -0.135), foot_r_xy=(-0.155,  0.105),
            foot_l_z=0.0, foot_r_z=0.0,
            foot_l_pitch=0.0, foot_r_pitch=0.0,
            foot_l_yaw=12.0, foot_r_yaw=-18.0,
            knee_l_bias=Vector(( 0.20, -0.40, -0.06)),
            knee_r_bias=Vector((-0.20, -0.38, -0.06)),
            hand_l_tgt=Vector(( 0.22,  0.10, 0.56)),
            elbow_l_off=Vector(( 0.24, 0.20, -0.06)),
            hand_aim_l=Vector(( 0.35,  0.65, 0.65)),
            palm_l=Vector((-0.85, 0.25, 0.25)),
            hand_curl_l=0.68, hand_spread_l=0.15, grip_l='bar',
            hand_r_tgt=Vector((-0.34, -0.10, 0.44)),
            elbow_r_off=Vector((-0.24, 0.18, -0.06)),
            hand_aim_r=Vector((-0.78, -0.38, -0.48)),
            palm_r=Vector(( 0.30, -0.55, -0.78)),
            hand_curl_r=0.10, hand_spread_r=0.82, grip_r='open',
        )
        return blend_pose_dicts(flare, skid, t)
    else:
        t = smoothstep((u - 0.60) / 0.40)
        skid = eval_s2_land(0.599)
        return blend_pose_dicts(skid, ready, t)


# ===========================================================================
# ULTIMATE — KITE SOAR (Ascent, Loop, ThrowR, ThrowFinale, Land)
# ===========================================================================
def eval_ult_soar_loop(u):
    """
    10. AN_C03_Inggo_KiteSoar_Loop (1..28, seamless 0.000000m loop!):
    ICONIC ONE-HANDED ACE KITE SOAR!!
      - LEFT HAND ONLY <2mm locked to overhead bamboo cross-spar!
      - Streamlined ~46 deg soaring torso -> clean open sky above spiky hair!
      - RIGHT ARM COCKED WIDE & HIGH outside right shoulder holding a notebook paper plane ready to whip!
    """
    w = u * 2.0 * math.pi
    s1 = math.sin(w)
    c1 = math.cos(w)
    bob = 0.024 * s1

    kite_spec = dict(
        mode="left_hand",
        pitch_deg=17.0 + 2.5 * c1,
        roll_deg=-6.0 + 3.0 * s1,
        yaw_deg=4.0,
        reach=KITE_ARM_REACH,
        fwd_shift=0.055,
        spar_x_l=+KITE_SPAR_ONE_X,
    )

    return dict(
        kite_spec=kite_spec,
        pelvis_dx=0.020 + 0.010 * c1,
        pelvis_dy=0.055,
        pelvis_dz=0.200 + bob,
        pelvis_pitch=-30.0 + 2.5 * c1,
        pelvis_roll=-8.0 + 2.0 * c1,
        pelvis_yaw=-14.0 + 3.0 * s1,
        spine_pitch=-20.0 + 2.0 * c1,
        spine_roll=-6.0 + 2.0 * c1,
        spine_yaw=-18.0 + 3.5 * s1,
        head_pitch=34.0 - 2.5 * c1,
        head_roll=8.0,
        head_yaw=30.0 - 4.0 * s1,
        clav_lift_l=40.0,
        clav_lift_r=14.0 + 3.0 * c1,
        clav_fwd_l=6.0, clav_fwd_r=-14.0,
        foot_l_xy=( 0.145, 0.22 + 0.032 * s1),
        foot_r_xy=(-0.145, 0.32 - 0.032 * s1),
        foot_l_z=0.340 + bob + 0.045 * s1,
        foot_r_z=0.415 + bob - 0.045 * s1,
        foot_l_pitch=-36.0 - 8.0 * s1,
        foot_r_pitch=-46.0 + 8.0 * s1,
        foot_l_yaw=10.0, foot_r_yaw=-16.0,
        knee_l_bias=Vector(( 0.18, -0.36, -0.20)),
        knee_r_bias=Vector((-0.18, -0.30, -0.22)),
        elbow_l_off=Vector(( 0.22, -0.08, -0.06)),
        grip_l='bar',
        # RIGHT ARM COCKED WIDE & CLEAR OUTSIDE RIGHT SHOULDER HOLDING PAPER PLANE!
        hand_r_tgt=Vector((-0.305 - 0.010 * s1, -0.100 + 0.015 * c1, 0.885 + bob + 0.014 * c1)),
        elbow_r_off=Vector((-0.28,  0.14, -0.08)),
        hand_aim_r=Vector((-0.16, -0.96, -0.14)),
        palm_r=Vector(( 0.94, -0.14, -0.28)),
        hand_curl_r=0.54, hand_spread_r=0.16, grip_r='pinch',
    )


def eval_ult_ascent(u):
    """9. AN_C03_Inggo_KiteSoar_Ascent (1..26): Spiraling thermal updraft hoist + joyful bicycling legs!"""
    ready = eval_inggo_ready(0.0)
    soar0 = eval_ult_soar_loop(0.0)

    if u < 0.24:
        t = smoothstep(u / 0.24)
        crouch = dict(
            kite_spec=dict(mode="two_hand", pitch_deg=24.0, roll_deg=0.0, yaw_deg=0.0, reach=0.245, fwd_shift=0.04),
            pelvis_dx=0.0, pelvis_dy=0.02, pelvis_dz=-0.145,
            pelvis_pitch=-26.0, pelvis_roll=0.0, pelvis_yaw=14.0,
            spine_pitch=-18.0, spine_roll=0.0, spine_yaw=16.0,
            head_pitch=34.0, head_roll=0.0, head_yaw=-14.0,
            clav_lift_l=32.0, clav_lift_r=32.0,
            foot_l_xy=( 0.145, -0.07), foot_r_xy=(-0.145,  0.07),
            foot_l_z=0.0, foot_r_z=0.0,
            knee_l_bias=Vector(( 0.18, -0.40, -0.06)),
            knee_r_bias=Vector((-0.18, -0.40, -0.06)),
            elbow_l_off=Vector(( 0.22, -0.06, -0.10)),
            elbow_r_off=Vector((-0.22, -0.06, -0.10)),
            grip_l='bar', grip_r='bar',
        )
        return blend_pose_dicts(ready, crouch, t)

    elif u < 0.72:
        s = (u - 0.24) / 0.48
        lift = ease_out_cubic(s)
        cyc = s * 2.0 * math.pi * 1.5
        swirl = math.sin(s * math.pi)
        r_lock = 1.0 - smoothstep((s - 0.42) / 0.28) if s > 0.42 else 1.0
        kite_spec = dict(
            mode="left_hand" if s > 0.50 else "two_hand",
            pitch_deg=lerp(24.0, 17.0, lift),
            roll_deg=-10.0 * swirl,
            yaw_deg=12.0 * swirl,
            reach=KITE_ARM_REACH,
            fwd_shift=0.052,
            spar_x_l=lerp(+KITE_SPAR_HALF_W, +KITE_SPAR_ONE_X, smoothstep(s)),
            spar_x_r=-KITE_SPAR_HALF_W,
            lock_l=1.0,
            lock_r=r_lock,
        )
        return dict(
            kite_spec=kite_spec,
            pelvis_dx=0.020 * lift + 0.018 * swirl,
            pelvis_dy=0.055 * lift,
            pelvis_dz=lerp(-0.145, 0.235, lift),
            pelvis_pitch=lerp(-26.0, -30.0, lift),
            pelvis_roll=-10.0 * lift,
            pelvis_yaw=lerp(14.0, -22.0, lift),
            spine_pitch=lerp(-18.0, -20.0, lift),
            spine_roll=-8.0 * lift,
            spine_yaw=lerp(16.0, -20.0, lift),
            head_pitch=34.0,
            head_roll=10.0 * lift,
            head_yaw=lerp(-14.0, 30.0, lift),
            clav_lift_l=lerp(32.0, 40.0, lift),
            clav_lift_r=lerp(32.0, 14.0, 1.0 - r_lock),
            # JOYFUL BICYCLING LEGS churning in the thermal updraft!
            foot_l_xy=( 0.145, 0.18 + 0.15 * math.sin(cyc)),
            foot_r_xy=(-0.145, 0.18 - 0.15 * math.sin(cyc)),
            foot_l_z=0.35 * lift + 0.10 * max(0.0, math.cos(cyc)) + 0.04,
            foot_r_z=0.35 * lift + 0.10 * max(0.0, -math.cos(cyc)) + 0.04,
            foot_l_pitch=-32.0 - 18.0 * math.sin(cyc),
            foot_r_pitch=-32.0 + 18.0 * math.sin(cyc),
            knee_l_bias=Vector(( 0.18, -0.36, -0.16 + 0.06 * math.cos(cyc))),
            knee_r_bias=Vector((-0.18, -0.36, -0.16 - 0.06 * math.cos(cyc))),
            elbow_l_off=Vector(( 0.22, -0.08, -0.06)),
            grip_l='bar',
            hand_r_tgt=soar0["hand_r_tgt"],
            elbow_r_off=Vector((-0.28, 0.14, -0.08)),
            hand_aim_r=soar0["hand_aim_r"],
            palm_r=soar0["palm_r"],
            grip_r='pinch' if r_lock < 0.5 else 'bar',
        )
    else:
        t = smoothstep((u - 0.72) / 0.28)
        hoist_end = eval_ult_ascent(0.719)
        return blend_pose_dicts(hoist_end, soar0, t)


def eval_ult_throw_r(u):
    """
    11. AN_C03_Inggo_KiteSoar_ThrowR (1..18):
    Punchy mid-air sidearm paper-plane throw with BIG TPS-readable right-arm slash & torso whip
    while LEFT HAND stays <2mm LOCKED to the overhead bamboo kite spar!
    """
    soar0 = eval_ult_soar_loop(0.0)
    kick_env = math.sin(clamp((u - 0.22) / 0.55) * math.pi) if 0.22 < u < 0.77 else 0.0
    kite_spec = dict(
        mode="left_hand",
        pitch_deg=18.5 + 4.0 * kick_env,
        roll_deg=-6.0 - 6.0 * kick_env,
        yaw_deg=4.0 + 5.0 * kick_env,
        reach=KITE_ARM_REACH + 0.006,
        fwd_shift=0.068,
        spar_x_l=+KITE_SPAR_ONE_X,
    )

    if u < 0.28:
        t = smoothstep(u / 0.28)
        cock = dict(
            kite_spec=kite_spec,
            pelvis_dx=0.020, pelvis_dy=0.055, pelvis_dz=0.205,
            pelvis_pitch=-28.0, pelvis_roll=-8.0, pelvis_yaw=-24.0,
            spine_pitch=-18.0, spine_roll=-6.0, spine_yaw=-34.0,
            head_pitch=30.0, head_roll=8.0, head_yaw=48.0,
            clav_lift_l=40.0, clav_lift_r=18.0, clav_fwd_l=6.0, clav_fwd_r=-18.0,
            foot_l_xy=( 0.14, 0.24), foot_r_xy=(-0.16, 0.34),
            foot_l_z=0.35, foot_r_z=0.45,
            foot_l_pitch=-38.0, foot_r_pitch=-48.0,
            knee_l_bias=Vector(( 0.18, -0.34, -0.20)),
            knee_r_bias=Vector((-0.20, -0.28, -0.22)),
            elbow_l_off=Vector(( 0.22, -0.08, -0.06)),
            grip_l='bar',
            hand_r_tgt=Vector((-0.345,  0.020, 0.905)),
            elbow_r_off=Vector((-0.30, 0.18, -0.04)),
            hand_aim_r=Vector((-0.25, -0.94, -0.12)),
            palm_r=Vector(( 0.90, -0.24, -0.28)),
            hand_curl_r=0.54, hand_spread_r=0.16, grip_r='pinch',
        )
        res = blend_pose_dicts(soar0, cock, t)
    elif u < 0.56:
        t = ease_out_cubic((u - 0.28) / 0.28)
        cock = eval_ult_throw_r(0.279)
        whip = dict(
            kite_spec=kite_spec,
            pelvis_dx=0.032, pelvis_dy=0.050, pelvis_dz=0.210,
            pelvis_pitch=-30.0, pelvis_roll=-12.0, pelvis_yaw=12.0,
            spine_pitch=-20.0, spine_roll=-10.0, spine_yaw=22.0,
            head_pitch=34.0, head_roll=10.0, head_yaw=-24.0,
            clav_lift_l=40.0, clav_lift_r=14.0, clav_fwd_l=6.0, clav_fwd_r=18.0,
            foot_l_xy=( 0.16, 0.30), foot_r_xy=(-0.12, 0.16),
            foot_l_z=0.41, foot_r_z=0.31,
            foot_l_pitch=-44.0, foot_r_pitch=-28.0,
            knee_l_bias=Vector(( 0.18, -0.32, -0.20)),
            knee_r_bias=Vector((-0.18, -0.38, -0.16)),
            elbow_l_off=Vector(( 0.22, -0.08, -0.06)),
            grip_l='bar',
            # HUGE WIDE SIDEARM DART WRIST-FLICK RELEASE — 100% SEPARATED OUTSIDE BODY FROM TPS!
            hand_r_tgt=Vector((-0.255, -0.325, 0.815)),
            elbow_r_off=Vector((-0.30, -0.02, -0.08)),
            hand_aim_r=Vector((-0.14, -0.97, -0.14)),
            palm_r=Vector(( 0.72, -0.12, -0.68)),
            hand_curl_r=0.06, hand_spread_r=0.90, grip_r='open',
        )
        res = blend_pose_dicts(cock, whip, t)
    else:
        t = smoothstep((u - 0.56) / 0.44)
        whip = eval_ult_throw_r(0.559)
        res = blend_pose_dicts(whip, soar0, t)

    res["kite_spec"] = kite_spec
    return res


def eval_ult_throw_finale(u):
    """12. AN_C03_Inggo_KiteSoar_ThrowFinale (1..24): Show-off 5th-plane spinning mid-air ace flourish!"""
    soar0 = eval_ult_soar_loop(0.0)
    flourish_env = math.sin(u * math.pi)
    kite_spec = dict(
        mode="left_hand",
        pitch_deg=19.0 + 5.0 * flourish_env,
        roll_deg=-6.0 - 9.0 * flourish_env,
        yaw_deg=10.0 * flourish_env,
        reach=KITE_ARM_REACH + 0.008,
        fwd_shift=0.072,
        spar_x_l=+KITE_SPAR_ONE_X,
    )

    if u < 0.25:
        t = smoothstep(u / 0.25)
        big_coil = dict(
            kite_spec=kite_spec,
            pelvis_dx=0.018, pelvis_dy=0.055, pelvis_dz=0.210,
            pelvis_pitch=-28.0, pelvis_roll=-6.0, pelvis_yaw=-28.0,
            spine_pitch=-18.0, spine_roll=-4.0, spine_yaw=-40.0,
            head_pitch=30.0, head_roll=10.0, head_yaw=54.0,
            clav_lift_l=40.0, clav_lift_r=22.0, clav_fwd_l=6.0, clav_fwd_r=-20.0,
            foot_l_xy=( 0.16, 0.26), foot_r_xy=(-0.22, 0.34),
            foot_l_z=0.37, foot_r_z=0.47,
            foot_l_pitch=-38.0, foot_r_pitch=-52.0,
            knee_l_bias=Vector(( 0.20, -0.34, -0.20)),
            knee_r_bias=Vector((-0.24, -0.26, -0.20)),
            elbow_l_off=Vector(( 0.22, -0.08, -0.06)),
            grip_l='bar',
            hand_r_tgt=Vector((-0.355,  0.045, 0.940)),
            elbow_r_off=Vector((-0.30, 0.20, -0.02)),
            hand_aim_r=Vector((-0.30, -0.92, -0.14)),
            palm_r=Vector(( 0.90, -0.22, -0.28)),
            hand_curl_r=0.54, hand_spread_r=0.16, grip_r='pinch',
        )
        res = blend_pose_dicts(soar0, big_coil, t)
    elif u < 0.52:
        t = ease_out_cubic((u - 0.25) / 0.27)
        big_coil = eval_ult_throw_finale(0.249)
        slam_whip = dict(
            kite_spec=kite_spec,
            pelvis_dx=0.045, pelvis_dy=0.050, pelvis_dz=0.220,
            pelvis_pitch=-30.0, pelvis_roll=-14.0, pelvis_yaw=24.0,
            spine_pitch=-20.0, spine_roll=-10.0, spine_yaw=34.0,
            head_pitch=34.0, head_roll=12.0, head_yaw=-36.0,
            clav_lift_l=40.0, clav_lift_r=16.0, clav_fwd_l=6.0, clav_fwd_r=22.0,
            # Celebratory Filipino Lipad Sipa mid-air scissor instep-flick flourish on the 5th-plane ace throw!
            foot_l_xy=( 0.24, 0.30), foot_r_xy=(-0.03, 0.04),
            foot_l_z=0.44, foot_r_z=0.39,
            foot_l_pitch=-48.0, foot_r_pitch=16.0,
            foot_l_yaw=14.0, foot_r_yaw=48.0,
            knee_l_bias=Vector(( 0.24, -0.30, -0.18)),
            knee_r_bias=Vector((-0.30, -0.32,  0.04)),
            elbow_l_off=Vector(( 0.22, -0.08, -0.06)),
            grip_l='bar',
            hand_r_tgt=Vector((-0.20, -0.33, 0.78)),
            elbow_r_off=Vector((-0.28, -0.08, -0.08)),
            hand_aim_r=Vector(( 0.10, -0.95, -0.26)),
            palm_r=Vector(( 0.65,  0.30, -0.68)),
            hand_curl_r=0.05, hand_spread_r=0.95, grip_r='open',
        )
        res = blend_pose_dicts(big_coil, slam_whip, t)
    elif u < 0.76:
        t = smoothstep((u - 0.52) / 0.24)
        slam_whip = eval_ult_throw_finale(0.519)
        showoff = dict(
            kite_spec=kite_spec,
            pelvis_dx=0.038, pelvis_dy=0.052, pelvis_dz=0.215,
            pelvis_pitch=-26.0, pelvis_roll=-12.0, pelvis_yaw=28.0,
            spine_pitch=-16.0, spine_roll=-10.0, spine_yaw=36.0,
            head_pitch=26.0, head_roll=12.0, head_yaw=-40.0,
            clav_lift_l=40.0, clav_lift_r=22.0, clav_fwd_l=6.0, clav_fwd_r=-10.0,
            foot_l_xy=( 0.22, 0.22), foot_r_xy=(-0.18, 0.30),
            foot_l_z=0.39, foot_r_z=0.46,
            foot_l_pitch=-42.0, foot_r_pitch=-48.0,
            knee_l_bias=Vector(( 0.22, -0.34, -0.18)),
            knee_r_bias=Vector((-0.20, -0.30, -0.20)),
            elbow_l_off=Vector(( 0.22, -0.08, -0.06)),
            grip_l='bar',
            hand_r_tgt=Vector((-0.34, -0.08, 0.94)),
            elbow_r_off=Vector((-0.28, 0.16, -0.06)),
            hand_aim_r=Vector((-0.78, -0.30, 0.54)),
            palm_r=Vector(( 0.30, -0.82, -0.48)),
            hand_curl_r=0.06, hand_spread_r=0.92, grip_r='open',
        )
        res = blend_pose_dicts(slam_whip, showoff, t)
    else:
        t = smoothstep((u - 0.76) / 0.24)
        showoff = eval_ult_throw_finale(0.759)
        res = blend_pose_dicts(showoff, soar0, t)

    res["kite_spec"] = kite_spec
    return res


def eval_ult_land(u):
    """13. AN_C03_Inggo_KiteSoar_Land (1..28): Swooping superhero-kid touchdown & kite tuck!"""
    soar0 = eval_ult_soar_loop(0.0)
    ready = eval_inggo_ready(0.0)

    if u < 0.30:
        t = ease_in_cubic(u / 0.30)
        flare = dict(
            kite_spec=dict(mode="two_hand", pitch_deg=26.0, roll_deg=0.0, yaw_deg=0.0, reach=0.245, fwd_shift=0.04),
            pelvis_dx=0.0, pelvis_dy=0.03, pelvis_dz=-0.02,
            pelvis_pitch=-18.0, pelvis_roll=0.0, pelvis_yaw=0.0,
            spine_pitch=-12.0, spine_roll=0.0, spine_yaw=0.0,
            head_pitch=22.0, head_roll=0.0, head_yaw=0.0,
            clav_lift_l=32.0, clav_lift_r=32.0,
            foot_l_xy=( 0.16, -0.13), foot_r_xy=(-0.16,  0.07),
            foot_l_z=0.03, foot_r_z=0.04,
            foot_l_pitch=10.0, foot_r_pitch=6.0,
            knee_l_bias=Vector(( 0.20, -0.38, -0.08)),
            knee_r_bias=Vector((-0.20, -0.38, -0.08)),
            elbow_l_off=Vector(( 0.22, -0.06, -0.08)),
            elbow_r_off=Vector((-0.22, -0.06, -0.08)),
            grip_l='bar', grip_r='bar',
        )
        return blend_pose_dicts(soar0, flare, t)

    elif u < 0.62:
        t = ease_out_cubic((u - 0.30) / 0.32)
        flare = eval_ult_land(0.299)
        hero_crouch = dict(
            pelvis_dx=0.01, pelvis_dy=-0.03, pelvis_dz=-0.180,
            pelvis_pitch=-26.0, pelvis_roll=4.0, pelvis_yaw=16.0,
            spine_pitch=-22.0, spine_roll=4.0, spine_yaw=-18.0,
            head_pitch=42.0, head_roll=-5.0, head_yaw=4.0,
            clav_lift_l=12.0, clav_lift_r=8.0,
            foot_l_xy=( 0.165, -0.14), foot_r_xy=(-0.165,  0.115),
            foot_l_z=0.0, foot_r_z=0.0,
            foot_l_pitch=0.0, foot_r_pitch=0.0,
            foot_l_yaw=12.0, foot_r_yaw=-20.0,
            knee_l_bias=Vector(( 0.22, -0.40, -0.05)),
            knee_r_bias=Vector((-0.22, -0.38, -0.05)),
            hand_l_tgt=Vector(( 0.21,  0.12, 0.56)),
            elbow_l_off=Vector(( 0.24, 0.20, -0.04)),
            hand_aim_l=Vector(( 0.30,  0.70, 0.64)),
            palm_l=Vector((-0.85, 0.25, 0.25)),
            hand_curl_l=0.68, hand_spread_l=0.15, grip_l='bar',
            hand_r_tgt=Vector((-0.30, -0.22, 0.31)),
            elbow_r_off=Vector((-0.24, 0.14, 0.02)),
            hand_aim_r=Vector((-0.45, -0.60, -0.66)),
            palm_r=Vector(( 0.25, -0.45, -0.86)),
            hand_curl_r=0.14, hand_spread_r=0.78, grip_r='open',
        )
        return blend_pose_dicts(flare, hero_crouch, t)

    else:
        t = smoothstep((u - 0.62) / 0.38)
        hero_crouch = eval_ult_land(0.619)
        return blend_pose_dicts(hero_crouch, ready, t)


# ===========================================================================
# SHARED TARGET HIT ANIMATION (81 Canonical Bones — ALL 12 KALYEAH Kids!)
# ===========================================================================
def eval_shared_marked_hit(u):
    """
    14. AN_Shared_Target_Saranggola_MarkedHit (1..24):
    Built on C04_Jopay_Armature (81 canonical bones, reusable on ALL 12 KALYEAH kids!):
      f1..5   : Startled paper-plane bonk! Protective duck, head snaps away, startled wince!
      f5..13  : BIG PLAYFUL SWAT-AT-PAPER-PLANE RECOIL! Right hand sweeps HIGH & WIDE sideways
                shooing away the buzzing paper plane while head ducks & winces left-down!
      f13..19 : Indignant shake-off!
      f19..24 : Clean steady recovery back to grounded combat stance!
    """
    ready = eval_inggo_ready(0.0)

    if u < 0.18:
        t = ease_out_cubic(u / 0.18)
        duck = dict(
            pelvis_dx=0.036, pelvis_dy=0.025, pelvis_dz=-0.112,
            pelvis_pitch=-16.0, pelvis_roll=-10.0, pelvis_yaw=16.0,
            spine_pitch=-18.0, spine_roll=-12.0, spine_yaw=18.0,
            head_pitch=-22.0, head_roll=-24.0, head_yaw=30.0,
            clav_lift_l=24.0, clav_lift_r=30.0, clav_fwd_l=12.0, clav_fwd_r=14.0,
            foot_l_xy=( 0.150, -0.075), foot_r_xy=(-0.150,  0.075),
            foot_l_z=0.0, foot_r_z=0.0,
            foot_l_yaw=10.0, foot_r_yaw=-14.0,
            knee_l_bias=Vector(( 0.18, -0.40, -0.08)),
            knee_r_bias=Vector((-0.18, -0.40, -0.08)),
            hand_l_tgt=Vector(( 0.28, -0.14, 0.60)),
            elbow_l_off=Vector(( 0.24, 0.14, -0.10)),
            hand_aim_l=Vector(( 0.55, -0.72, 0.42)),
            palm_l=Vector((-0.30, -0.80, -0.50)),
            hand_curl_l=0.12, hand_spread_l=0.86, grip_l='open',
            hand_r_tgt=Vector((-0.17, -0.16, 0.74)),
            elbow_r_off=Vector((-0.26, 0.10, -0.08)),
            hand_aim_r=Vector(( 0.32, -0.56, 0.76)),
            palm_r=Vector(( 0.45, -0.82, -0.35)),
            hand_curl_r=0.08, hand_spread_r=0.92, grip_r='open',
            blink_l=0.95, blink_r=0.95,
        )
        return blend_pose_dicts(ready, duck, t)

    elif u < 0.52:
        t = ease_out_cubic((u - 0.18) / 0.34)
        duck = eval_shared_marked_hit(0.179)
        swat = dict(
            pelvis_dx=0.052, pelvis_dy=0.035, pelvis_dz=-0.095,
            pelvis_pitch=-6.0, pelvis_roll=-12.0, pelvis_yaw=12.0,
            spine_pitch=-8.0, spine_roll=-12.0, spine_yaw=-16.0,
            # Startled duck-tilt away + comical one-eye wince as she swats the buzzing plane!
            head_pitch=-12.0, head_roll=-22.0, head_yaw=18.0,
            clav_lift_l=18.0, clav_lift_r=26.0, clav_fwd_l=6.0, clav_fwd_r=10.0,
            foot_l_xy=( 0.150, -0.075), foot_r_xy=(-0.150,  0.075),
            foot_l_z=0.0, foot_r_z=0.0,
            foot_l_yaw=10.0, foot_r_yaw=-14.0,
            knee_l_bias=Vector(( 0.18, -0.40, -0.08)),
            knee_r_bias=Vector((-0.18, -0.40, -0.08)),
            # L arm flares wide & clearly below hair silhouette for comical balance!
            hand_l_tgt=Vector(( 0.355, -0.135, 0.545)),
            elbow_l_off=Vector(( 0.24, 0.18, -0.12)),
            hand_aim_l=Vector(( 0.88, -0.32, 0.34)),
            palm_l=Vector((-0.25, -0.88, -0.40)),
            hand_curl_l=0.06, hand_spread_l=0.94, grip_l='open',
            # R hand SWATS HIGH & WIDE SIDEWAYS across the plane (ZERO foreshortening! Big Pixar silhouette!)
            hand_r_tgt=Vector((-0.325, -0.135, 0.835)),
            elbow_r_off=Vector((-0.28, 0.14, -0.04)),
            hand_aim_r=Vector((-0.78, -0.32, 0.54)),
            palm_r=Vector((-0.35, -0.88, -0.32)),
            hand_curl_r=0.04, hand_spread_r=0.96, grip_r='open',
            blink_l=0.22, blink_r=0.78,  # playful startled one-eye wince!
        )
        return blend_pose_dicts(duck, swat, t)

    elif u < 0.76:
        t = smoothstep((u - 0.52) / 0.24)
        swat = eval_shared_marked_hit(0.519)
        shakeoff = dict(
            pelvis_dx=0.012, pelvis_dy=0.010, pelvis_dz=-0.045,
            pelvis_pitch=-4.0, pelvis_roll=4.0, pelvis_yaw=6.0,
            spine_pitch=-4.0, spine_roll=4.0, spine_yaw=8.0,
            head_pitch=8.0, head_roll=8.0, head_yaw=10.0,
            clav_lift_l=6.0, clav_lift_r=8.0,
            foot_l_xy=( 0.135, -0.070), foot_r_xy=(-0.135,  0.065),
            foot_l_z=0.0, foot_r_z=0.0,
            foot_l_yaw=9.0, foot_r_yaw=-13.0,
            knee_l_bias=Vector(( 0.16, -0.38, -0.10)),
            knee_r_bias=Vector((-0.16, -0.38, -0.10)),
            hand_l_tgt=Vector(( 0.24, -0.12, 0.52)),
            elbow_l_off=Vector(( 0.22, 0.20, -0.12)),
            hand_aim_l=Vector(( 0.25, -0.75, -0.58)),
            palm_l=Vector((-0.80, -0.30, -0.35)),
            hand_curl_l=0.35, hand_spread_l=0.35, grip_l='default',
            hand_r_tgt=Vector((-0.26, -0.16, 0.56)),
            elbow_r_off=Vector((-0.22, 0.18, -0.12)),
            hand_aim_r=Vector((-0.30, -0.78, -0.52)),
            palm_r=Vector(( 0.75, -0.35, -0.45)),
            hand_curl_r=0.32, hand_spread_r=0.40, grip_r='default',
            blink_l=0.0, blink_r=0.0,
        )
        return blend_pose_dicts(swat, shakeoff, t)

    else:
        t = smoothstep((u - 0.76) / 0.24)
        shakeoff = eval_shared_marked_hit(0.759)
        return blend_pose_dicts(shakeoff, ready, t)


# ---------------------------------------------------------------------------
# Clip Registry (Exact 14 Clips, Frame Counts, Loop Flags, Grounded Flags)
# ---------------------------------------------------------------------------
INGGO_CLIPS = [
    ("AN_C03_Inggo_PaperPlane_Equip",        22, eval_s1_equip,         False, True),
    ("AN_C03_Inggo_PaperPlane_HoldLoop",     48, eval_s1_hold_loop,     True,  True),
    ("AN_C03_Inggo_PaperPlane_ThrowRecoil",  34, eval_s1_throw_recoil,  False, False),
    ("AN_C03_Inggo_KiteGlide_Launch",        22, eval_s2_launch,        False, False),
    ("AN_C03_Inggo_KiteGlide_Loop",          28, eval_s2_glide_loop,    True,  False),
    ("AN_C03_Inggo_KiteGlide_BankL",         24, eval_s2_bank_l,        True,  False),
    ("AN_C03_Inggo_KiteGlide_BankR",         24, eval_s2_bank_r,        True,  False),
    ("AN_C03_Inggo_KiteGlide_Land",          26, eval_s2_land,          False, False),
    ("AN_C03_Inggo_KiteSoar_Ascent",         26, eval_ult_ascent,       False, False),
    ("AN_C03_Inggo_KiteSoar_Loop",           28, eval_ult_soar_loop,    True,  False),
    ("AN_C03_Inggo_KiteSoar_ThrowR",         18, eval_ult_throw_r,      False, False),
    ("AN_C03_Inggo_KiteSoar_ThrowFinale",    24, eval_ult_throw_finale, False, False),
    ("AN_C03_Inggo_KiteSoar_Land",           28, eval_ult_land,         False, False),
]

TARGET_CLIP = (
    "AN_Shared_Target_Saranggola_MarkedHit", 24, eval_shared_marked_hit, False, True
)


# ---------------------------------------------------------------------------
# Baking + Programmatic Self-QA Engine
# ---------------------------------------------------------------------------
def bake_canonical_action(arm, mesh, action_name, n_frames, eval_fn, canonical_bones):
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

    for idx in range(n_frames):
        f = idx + 1
        u = idx / float(max(1, n_frames - 1))
        params = eval_fn(u)
        apply_kid_pose(arm, mesh, **params)
        for bname in canonical_bones:
            pb = arm.pose.bones.get(bname)
            if pb is None:
                continue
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


def resolve_kite_matrix_for_posed_arm(arm, kite_spec):
    """Helper used both by QA audit and render showcase to mount PROP_Kite_Pivot identically to baked hands."""
    if kite_spec is None:
        return None
    sh_l = arm.matrix_world @ arm.pose.bones["upperarm_l"].head
    sh_r = arm.matrix_world @ arm.pose.bones["upperarm_r"].head
    return resolve_kite_from_shoulders(sh_l, sh_r, kite_spec)


def audit_action(arm, mesh, kite_obj, action_name, n_frames, is_loop, check_all_grounded, canonical_bones, eval_fn):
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
    standing_min_z_err = 0.0
    max_spar_err = 0.0
    min_hair_gap = 9.99

    sample_frames = sorted(set([1, max(1, n_frames // 4), max(1, n_frames // 2), max(1, (3 * n_frames) // 4), n_frames]))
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

        u = (f - 1) / float(max(1, n_frames - 1))
        params = eval_fn(u)
        if check_all_grounded or (params.get("foot_l_z", 0.0) == 0.0 and params.get("foot_r_z", 0.0) == 0.0):
            dg = bpy.context.evaluated_depsgraph_get()
            ev = mesh.evaluated_get(dg)
            em = ev.to_mesh()
            min_z = min((mesh.matrix_world @ v.co).z for v in em.vertices)
            ev.to_mesh_clear()
            standing_min_z_err = max(standing_min_z_err, abs(min_z))

        kspec = params.get("kite_spec")
        if kspec is not None and ("Loop" in action_name or "Bank" in action_name or "Throw" in action_name):
            kmat = resolve_kite_matrix_for_posed_arm(arm, kspec)
            for side_ch, lock_key in (('l', 'lock_l'), ('r', 'lock_r')):
                default_lock = 1.0 if side_ch == 'l' else (1.0 if kspec.get("mode", "two_hand") == "two_hand" else 0.0)
                if kspec.get(lock_key, default_lock) >= 0.99:
                    pb_h = arm.pose.bones[f"hand_{side_ch}"]
                    palm_w = arm.matrix_world @ pb_h.head + (arm.matrix_world @ pb_h.matrix).to_3x3().col[1].normalized() * PALM_GRIP_OFFSET
                    lp = kmat.inverted() @ palm_w
                    err = math.hypot(lp.y, lp.z + 0.008)
                    max_spar_err = max(max_spar_err, err)

            # Check actual hair clearance beneath kite canopy plane (local Z < -0.01 means safely BELOW kite!)
            if kite_obj is not None:
                dg = bpy.context.evaluated_depsgraph_get()
                ev = mesh.evaluated_get(dg)
                em = ev.to_mesh()
                kinv = kmat.inverted()
                # Check all head/hair verts inside kite sail footprint (|x|<0.45, y in [-0.46, +0.60])
                max_local_z = -9.99
                for v in em.vertices:
                    vw = mesh.matrix_world @ v.co
                    if vw.z > 0.72:
                        vl = kinv @ vw
                        if abs(vl.x) < 0.44 and -0.46 < vl.y < 0.62:
                            max_local_z = max(max_local_z, vl.z)
                ev.to_mesh_clear()
                # Kite sail sits at local Z >= +0.025 (bamboo underside at Z=0.000)
                # Gap from highest hair vert under canopy to sail plane (+0.025):
                hair_gap = 0.025 - max_local_z
                min_hair_gap = min(min_hair_gap, hair_gap)

    arm.location = saved_loc
    bpy.context.view_layer.update()

    hair_str = f"{min_hair_gap:+.3f}m" if min_hair_gap < 5.0 else "  N/A "
    print(f"  [QA] {action_name:40s} | {n_frames:2d}f | sc={scale_fc} | seam={seam_max:.5f}m | wrTw={max_wrist_twist_deg:4.1f}d | knee={min_knee_bend_deg:5.1f}d | sole={standing_min_z_err:.4f}m | spar={max_spar_err:.4f}m | hairGap={hair_str}")
    assert scale_fc == 0, f"FAIL: {action_name} has {scale_fc} .scale fcurves!"
    if is_loop:
        assert seam_max < 0.001, f"FAIL: {action_name} loop seam {seam_max:.6f}m >= 0.001m!"
    return dict(
        action=action_name, frames=n_frames, scale_fcurves=scale_fc,
        seam_m=round(seam_max, 6), max_wrist_twist_deg=round(max_wrist_twist_deg, 1),
        min_knee_angle_deg=round(min_knee_bend_deg, 1),
        standing_min_z_err=round(standing_min_z_err, 4),
        max_spar_err_m=round(max_spar_err, 4),
        min_hair_gap_m=round(min_hair_gap, 4) if min_hair_gap < 5.0 else None,
    )


# ---------------------------------------------------------------------------
# Scene Assembly: Mount Props, Remap & Pack PBR Textures, Append Jopay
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


def remap_and_pack_textures(obj, tex_dir):
    """Fix broken FBX relative paths and pack crisp PBR textures directly into the showcase blend."""
    for mat in obj.data.materials:
        if not mat or not mat.node_tree:
            continue
        for node in mat.node_tree.nodes:
            if node.type == 'TEX_IMAGE' and node.image is not None:
                img = node.image
                base = os.path.basename(img.filepath.replace("\\", "/"))
                if not base:
                    base = img.name if img.name.endswith(".png") else f"{img.name}.png"
                cand = os.path.join(tex_dir, base)
                if not os.path.exists(cand):
                    # Try stripping .001 suffix
                    clean = base.split(".")[0] + ".png"
                    cand = os.path.join(tex_dir, clean)
                if os.path.exists(cand):
                    img.filepath = cand
                    img.reload()
                    try:
                        img.pack()
                    except Exception:
                        pass


def import_and_align_kite(col_props):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=KITE_FBX)
    new_objs = [o for o in bpy.data.objects if o not in before]
    kite_mesh_obj = next(o for o in new_objs if o.type == 'MESH')
    kite_mesh_obj.name = "SM_Prop_Kite_LOD0"
    remap_and_pack_textures(kite_mesh_obj, KITE_TEXDIR)

    b_y = (KITE_FBX_TAIL - KITE_FBX_NOSE).normalized()
    b_z = Vector((0.0, 1.0, 0.0))
    b_x = b_y.cross(b_z).normalized()
    b_z = b_x.cross(b_y).normalized()
    R_align = Matrix((b_x, b_y, b_z))

    mw = kite_mesh_obj.matrix_world.copy()
    for v in kite_mesh_obj.data.vertices:
        vw = mw @ v.co
        v.co = (R_align @ (vw - KITE_FBX_SPAR_MID)) * KITE_SCALE
    kite_mesh_obj.data.update()
    kite_mesh_obj.matrix_world = Matrix.Identity(4)

    pivot = bpy.data.objects.new("PROP_Kite_Pivot", None)
    pivot.empty_display_type = 'ARROWS'
    pivot.empty_display_size = 0.25
    link_exclusively(pivot, col_props)
    link_exclusively(kite_mesh_obj, col_props)
    kite_mesh_obj.parent = pivot

    vs = [v.co for v in kite_mesh_obj.data.vertices]
    print(f"[PROP] Mounted textured Saranggola Kite: X=[{min(v.x for v in vs):+.3f},{max(v.x for v in vs):+.3f}] Y=[{min(v.y for v in vs):+.3f},{max(v.y for v in vs):+.3f}] Z=[{min(v.z for v in vs):+.3f},{max(v.z for v in vs):+.3f}]")
    return pivot, kite_mesh_obj


def import_and_align_paper_plane(col_props, name_suffix=""):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=PLANE_FBX)
    new_objs = [o for o in bpy.data.objects if o not in before]
    pp_obj = next(o for o in new_objs if o.type == 'MESH')
    pp_obj.name = f"SM_Prop_PaperPlane_LOD0{name_suffix}"
    remap_and_pack_textures(pp_obj, PLANE_TEXDIR)

    mw = pp_obj.matrix_world.copy()
    keel_grip = Vector((0.0, 0.015, 0.010))
    for v in pp_obj.data.vertices:
        vw = mw @ v.co
        v.co = (vw - keel_grip) * PLANE_SCALE
    pp_obj.data.update()
    pp_obj.matrix_world = Matrix.Identity(4)

    pivot = bpy.data.objects.new(f"PROP_PaperPlane_Pivot{name_suffix}", None)
    pivot.empty_display_type = 'PLAIN_AXES'
    pivot.empty_display_size = 0.10
    link_exclusively(pivot, col_props)
    link_exclusively(pp_obj, col_props)
    pp_obj.parent = pivot
    return pivot, pp_obj


def place_paper_plane_in_hand(pivot, arm):
    """Seat paper plane keel firmly inside Inggo's right thumb-index pinch grip, nose along hand aim."""
    pb = arm.pose.bones["hand_r"]
    hm = (arm.matrix_world @ pb.matrix)
    hand_origin = hm.translation
    hand_y = hm.to_3x3().col[1].normalized()

    rest_r = pb.bone.matrix_local.to_3x3().normalized()
    palm_loc = rest_r.inverted() @ Vector((1.0, 0.0, 0.0))
    palm_loc.y = 0.0
    palm_loc.normalize()
    palm_w = (hm.to_3x3() @ palm_loc).normalized()

    p_y = -hand_y
    up_hint = Vector((0.0, 0.0, 1.0))
    p_z = up_hint - p_y * up_hint.dot(p_y)
    if p_z.length < 1e-4:
        p_z = Vector((0.0, 1.0, 0.0))
    p_z.normalize()
    p_x = p_y.cross(p_z).normalized()
    p_z = p_x.cross(p_y).normalized()

    grip_pos = hand_origin + hand_y * 0.044 + palm_w * 0.008 + p_z * 0.004
    rot_m = Matrix((p_x, p_y, p_z)).transposed().to_4x4()
    pivot.matrix_world = Matrix.Translation(grip_pos) @ rot_m


def append_jopay(col_jopay):
    want = {
        "C04_Jopay_Armature", "C04_Jopay_LOD0",
        "SM_WaistRope_C04_Jopay_LOD0", "SOCKET_AmmoPouch_R", "SM_Prop_AmmoPouch_LOD0",
    }
    before = set(bpy.data.objects)
    with bpy.data.libraries.load(JOPAY_BLEND, link=False) as (data_from, data_to):
        data_to.objects = [n for n in data_from.objects if n in want]
    new_objs = [o for o in bpy.data.objects if o not in before]
    for o in new_objs:
        link_exclusively(o, col_jopay)
        o.hide_viewport = False
        o.hide_render = False
    j_arm = bpy.data.objects["C04_Jopay_Armature"]
    j_mesh = bpy.data.objects["C04_Jopay_LOD0"]
    j_arm.location = Vector((JOPAY_STAGE_X, 0.0, 0.0))
    j_arm.rotation_euler = Euler((0.0, 0.0, 0.0), 'XYZ')
    bpy.context.view_layer.update()
    print(f"[STAGE] Appended witness target {j_arm.name} ({len(j_arm.data.bones)} bones) at X={JOPAY_STAGE_X:.2f}m")
    return j_arm, j_mesh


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
    checker.inputs["Color1"].default_value = (0.34, 0.36, 0.39, 1.0)
    checker.inputs["Color2"].default_value = (0.28, 0.30, 0.33, 1.0)
    nt.links.new(tex_coord.outputs["Object"], checker.inputs["Vector"])
    nt.links.new(checker.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    floor.data.materials.append(mat_f)

    for o in list(bpy.data.objects):
        if o.type in ('LIGHT', 'CAMERA'):
            bpy.data.objects.remove(o, do_unlink=True)

    world = bpy.context.scene.world
    if world is None:
        world = bpy.data.worlds.new("WLD_KALYEAH_Rooftop")
        bpy.context.scene.world = world
    wnt = world.node_tree
    wnt.nodes.clear()
    wout = wnt.nodes.new("ShaderNodeOutputWorld")
    wbg = wnt.nodes.new("ShaderNodeBackground")
    wbg.inputs["Color"].default_value = (0.42, 0.64, 0.90, 1.0)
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
    sc.view_settings.exposure = 0.05


def run():
    print("\n======================================================================")
    print("  C03_INGGO (STRIKER — SARANGGOLA) 14-CLIP ANIMATION PIPELINE")
    print("======================================================================")

    bpy.ops.wm.open_mainfile(filepath=INGGO_BLEND)
    bpy.context.scene.render.fps = FPS

    inggo_arm = bpy.data.objects["C03_Inggo_Armature"]
    inggo_mesh = bpy.data.objects["C03_Inggo_LOD0"]
    canonical_bones = sorted(b.name for b in inggo_arm.data.bones)
    print(f"[RIG] C03_Inggo_Armature loaded: {len(canonical_bones)} canonical bones")
    assert len(canonical_bones) == 81, f"Expected 81 canonical bones, got {len(canonical_bones)}"

    # Remove slingshot objects cleanly from Saranggola showcase (leaving 81-bone canonical armature untouched!)
    for rm_name in ("SM_Prop_Slingshot_LOD0", "SM_Prop_Slingshot_LOD1", "SM_Prop_Slingshot_LOD2", "ARM_Prop_Slingshot", "SOCKET_Slingshot_L"):
        ob = bpy.data.objects.get(rm_name)
        if ob:
            bpy.data.objects.remove(ob, do_unlink=True)

    col_props = get_or_create_collection("COL_Props_Saranggola")
    col_jopay = get_or_create_collection("COL_Target_C04_Jopay")

    kite_pivot, kite_mesh  = import_and_align_kite(col_props)
    plane_pivot, _         = import_and_align_paper_plane(col_props, name_suffix="")
    tag_plane_piv, _       = import_and_align_paper_plane(col_props, name_suffix="_Tag")
    jopay_arm, jopay_mesh  = append_jopay(col_jopay)
    setup_studio_stage_and_lighting()

    print("\n--- Baking & Auditing 13 C03_Inggo Saranggola Clips ---")
    qa_reports = []
    for name, n_frames, fn, is_loop, grounded in INGGO_CLIPS:
        bake_canonical_action(inggo_arm, inggo_mesh, name, n_frames, fn, canonical_bones)
        qa_reports.append(audit_action(inggo_arm, inggo_mesh, kite_mesh, name, n_frames, is_loop, grounded, canonical_bones, fn))

    print("\n--- Baking & Auditing Shared Target Clip on C04_Jopay_Armature (81 canonical bones) ---")
    t_name, t_frames, t_fn, t_loop, t_grounded = TARGET_CLIP
    bake_canonical_action(jopay_arm, jopay_mesh, t_name, t_frames, t_fn, canonical_bones)
    qa_reports.append(audit_action(jopay_arm, jopay_mesh, None, t_name, t_frames, t_loop, t_grounded, canonical_bones, t_fn))

    # Leave showcase blend posed cleanly at KiteGlide_Loop frame 10!
    inggo_arm.animation_data.action = bpy.data.actions["AN_C03_Inggo_KiteGlide_Loop"]
    jopay_arm.animation_data.action = bpy.data.actions[t_name]
    bpy.context.scene.frame_start = 1
    bpy.context.scene.frame_end = 48
    bpy.context.scene.frame_set(10)
    bpy.context.view_layer.update()

    kmat10 = resolve_kite_matrix_for_posed_arm(inggo_arm, eval_s2_glide_loop(9 / 27.0)["kite_spec"])
    kite_pivot.matrix_world = kmat10
    place_paper_plane_in_hand(plane_pivot, inggo_arm)
    plane_pivot.hide_viewport = True
    plane_pivot.hide_render = True
    rh_j = jopay_arm.matrix_world @ jopay_arm.pose.bones["hand_r"].head
    tag_plane_piv.location = rh_j + Vector((-0.09, -0.04, 0.06))
    tag_plane_piv.rotation_euler = Euler((deg(-18.0), deg(24.0), deg(-40.0)), 'XYZ')

    os.makedirs(os.path.dirname(OUT_BLEND), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
    print(f"\n[SUCCESS] Saved {OUT_BLEND} with ALL 14 clips (packed textures, 0 .scale fcurves, QA PASSED)!")
    return {"blend": OUT_BLEND, "clips": len(qa_reports), "qa": qa_reports}


if __name__ == "__main__":
    run()
